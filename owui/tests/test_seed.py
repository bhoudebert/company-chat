import json
from pathlib import Path

import pytest

from company_chat_owui.seed import (
    base_model_form,
    expand,
    load_settings,
    model_form,
    read_env_file,
)

PRESETS = Path(__file__).resolve().parents[1] / "presets"


def test_env_file_parsing(tmp_path):
    (tmp_path / ".env").write_text("# comment\nA=1\nB='two'\n\nC=x=y\n")
    assert read_env_file(tmp_path / ".env") == {"A": "1", "B": "two", "C": "x=y"}


def test_process_environment_wins_over_env_file(tmp_path):
    (tmp_path / ".env").write_text("COMPANY_NAME=FromFile\n")
    assert load_settings(tmp_path, {})["COMPANY_NAME"] == "FromFile"
    assert load_settings(tmp_path, {"COMPANY_NAME": "FromEnv"})["COMPANY_NAME"] == "FromEnv"


def test_expand_nested_values():
    value = {"a": "${X} Assistant", "b": ["${X}"], "c": 3}
    assert expand(value, {"X": "Acme"}) == {"a": "Acme Assistant", "b": ["Acme"], "c": 3}


def test_expand_rejects_unknown_variables():
    with pytest.raises(KeyError):
        expand("${MISSING}", {})


def test_every_preset_expands_with_the_defaults():
    settings = load_settings(Path("/nonexistent"), {})
    for name in ("models.json", "knowledge.json", "functions.json"):
        expand(json.loads((PRESETS / name).read_text()), settings)


def test_model_form_wires_knowledge_and_legacy_rag():
    preset = {
        "id": "assistant",
        "name": "Assistant",
        "base_model_id": "qwen3:14b",
        "params": {"function_calling": "legacy"},
        "suggestions": ["Hi"],
    }
    form = model_form(preset, "Be nice.", [{"id": "k1", "name": "Handbook"}])
    assert form["params"] == {"function_calling": "legacy", "system": "Be nice."}
    assert form["meta"]["knowledge"][0] == {
        "id": "k1",
        "name": "Handbook",
        "description": "",
        "type": "collection",
    }
    assert form["access_grants"][0]["principal_id"] == "*"


def test_base_model_is_shared_but_hidden():
    form = base_model_form("qwen3:8b")
    assert form["base_model_id"] is None
    assert form["meta"]["hidden"] is True
    assert form["access_grants"][0]["permission"] == "read"
