"""Apply the repository's Open WebUI setup (functions, knowledge, model presets). Idempotent."""

from __future__ import annotations

import json
import os
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from .client import OpenWebUI

PUBLIC_READ = [{"principal_type": "user", "principal_id": "*", "permission": "read"}]

DEFAULTS = {
    "COMPANY_NAME": "Northwind Robotics",
    "OPEN_WEBUI_URL": "http://localhost:3080",
    "OLLAMA_BASE_URL": "http://host.docker.internal:11434",
    "LOCAL_CHAT_MODEL": "qwen3:8b",
    "CLAUDE_CHAT_MODEL": "claude-sonnet-5-5",
    "GUARD_MODEL": "qwen3:8b",
}


def read_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        values[key.strip()] = value.strip().strip("'\"")
    return values


def load_settings(repo_root: Path, environ: Mapping[str, str] | None = None) -> dict[str, str]:
    """Defaults, then .env, then the process environment (highest)."""
    environ = os.environ if environ is None else environ
    return {**DEFAULTS, **read_env_file(repo_root / ".env"), **environ}


def expand(value: Any, settings: Mapping[str, str]) -> Any:
    """Replace ${VAR} in every string of a JSON-like value; unknown variables are an error."""
    if isinstance(value, str):

        def sub(match: re.Match) -> str:
            name = match.group(1)
            if name not in settings:
                raise KeyError(f"undefined variable ${{{name}}}")
            return settings[name]

        return re.sub(r"\$\{(\w+)\}", sub, value)
    if isinstance(value, list):
        return [expand(v, settings) for v in value]
    if isinstance(value, dict):
        return {k: expand(v, settings) for k, v in value.items()}
    return value


def model_form(preset: dict, system_prompt: str, knowledge: list[dict]) -> dict:
    params = dict(preset.get("params", {}))
    params["system"] = system_prompt
    return {
        "id": preset["id"],
        "base_model_id": preset["base_model_id"],
        "name": preset["name"],
        "meta": {
            "description": preset.get("description"),
            "knowledge": [
                {
                    "id": k["id"],
                    "name": k["name"],
                    "description": k.get("description", ""),
                    "type": "collection",
                }
                for k in knowledge
            ],
            "suggestion_prompts": [{"content": s} for s in preset.get("suggestions", [])],
            "capabilities": {"vision": False, "file_upload": True, "citations": True},
        },
        "params": params,
        "access_grants": PUBLIC_READ,
        "is_active": True,
    }


def base_model_form(model_id: str) -> dict:
    """Register a served model so users may use presets built on it (Open WebUI checks every hop),
    hidden from the model picker so people choose an assistant, not a raw model."""
    return {
        "id": model_id,
        "base_model_id": None,
        "name": model_id,
        "meta": {"hidden": True},
        "params": {},
        "access_grants": PUBLIC_READ,
        "is_active": True,
    }


def seed(repo_root: Path, log=print) -> None:
    settings = load_settings(repo_root)
    owui_dir = repo_root / "owui"
    presets = owui_dir / "presets"

    client = OpenWebUI(settings["OPEN_WEBUI_URL"])
    log(f"waiting for Open WebUI at {settings['OPEN_WEBUI_URL']}")
    client.wait_ready()
    client.sign_in(settings["ADMIN_EMAIL"], settings["ADMIN_PASSWORD"])

    # Functions (filters, actions...)
    for fn in expand(json.loads((presets / "functions.json").read_text()), settings):
        content = (owui_dir / "functions" / fn["file"]).read_text(encoding="utf-8")
        client.upsert_function(fn["id"], fn["name"], content, fn.get("description", ""))
        client.set_function_state(fn["id"], fn.get("active", True), fn.get("global", False))
        if fn.get("valves"):
            client.update_valves(fn["id"], fn["valves"])
        log(f"function  {fn['id']}: active={fn.get('active', True)} global={fn.get('global')}")

    # Knowledge bases: one per folder of knowledge/, filled with its PDFs
    knowledge_by_key: dict[str, dict] = {}
    for key, kb in expand(json.loads((presets / "knowledge.json").read_text()), settings).items():
        record = client.ensure_knowledge(kb["name"], kb["description"])
        client._json(
            "POST",
            f"/api/v1/knowledge/{record['id']}/access/update",
            json={"access_grants": PUBLIC_READ},
        )
        present = client.knowledge_file_names(record["id"])
        for pdf in sorted((repo_root / "knowledge" / key).glob("*.pdf")):
            if pdf.name in present:
                continue
            uploaded = client.upload_file(pdf)
            client.add_to_knowledge(record["id"], uploaded["id"])
            log(f"knowledge {key}: indexed {pdf.name}")
        knowledge_by_key[key] = {**record, "description": kb["description"]}
        log(f"knowledge {key}: '{kb['name']}' ready")

    # Model presets: skipped when their base model is not served
    available = client.base_model_ids()
    system_prompt = None
    for preset in expand(json.loads((presets / "models.json").read_text()), settings):
        if preset["base_model_id"] not in available:
            log(
                f"model     {preset['id']}: skipped, base model {preset['base_model_id']} not found"
            )
            continue
        prompt_file = preset.get("system_prompt_file")
        system_prompt = expand((presets / prompt_file).read_text(), settings) if prompt_file else ""
        knowledge = [knowledge_by_key[k] for k in preset.get("knowledge", [])]
        client.upsert_model(base_model_form(preset["base_model_id"]))
        client.upsert_model(model_form(preset, system_prompt.strip(), knowledge))
        log(f"model     {preset['id']}: on {preset['base_model_id']}")
