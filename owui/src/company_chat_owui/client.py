"""The few Open WebUI admin API calls the seed needs."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import httpx


class OpenWebUI:
    def __init__(self, base_url: str, timeout: float = 120.0) -> None:
        self.http = httpx.Client(base_url=base_url.rstrip("/"), timeout=timeout)

    def wait_ready(self, seconds: int = 180) -> None:
        deadline = time.monotonic() + seconds
        while True:
            try:
                if self.http.get("/health").status_code == 200:
                    return
            except httpx.TransportError:
                pass
            if time.monotonic() > deadline:
                raise TimeoutError(f"Open WebUI not ready at {self.http.base_url}")
            time.sleep(2)

    def sign_in(self, email: str, password: str) -> None:
        res = self.http.post("/api/v1/auths/signin", json={"email": email, "password": password})
        res.raise_for_status()
        self.http.headers["Authorization"] = f"Bearer {res.json()['token']}"

    def _json(self, method: str, path: str, **kwargs) -> Any:
        res = self.http.request(method, path, **kwargs)
        if res.status_code >= 400:
            raise RuntimeError(f"{method} {path} -> {res.status_code}: {res.text[:500]}")
        return res.json()

    # Functions ------------------------------------------------------------------
    def upsert_function(self, fid: str, name: str, content: str, description: str) -> None:
        form = {"id": fid, "name": name, "content": content, "meta": {"description": description}}
        exists = self.http.get(f"/api/v1/functions/id/{fid}").status_code == 200
        path = f"/api/v1/functions/id/{fid}/update" if exists else "/api/v1/functions/create"
        self._json("POST", path, json=form)

    def set_function_state(self, fid: str, active: bool, is_global: bool) -> None:
        current = self._json("GET", f"/api/v1/functions/id/{fid}")
        if bool(current.get("is_active")) != active:
            self._json("POST", f"/api/v1/functions/id/{fid}/toggle")
        if bool(current.get("is_global")) != is_global:
            self._json("POST", f"/api/v1/functions/id/{fid}/toggle/global")

    def update_valves(self, fid: str, valves: dict[str, Any]) -> None:
        self._json("POST", f"/api/v1/functions/id/{fid}/valves/update", json=valves)

    # Knowledge ------------------------------------------------------------------
    def knowledge_by_name(self, name: str) -> dict | None:
        data = self._json("GET", "/api/v1/knowledge/")
        items = data.get("items", data) if isinstance(data, dict) else data
        return next((k for k in items if k.get("name") == name), None)

    def ensure_knowledge(self, name: str, description: str) -> dict:
        found = self.knowledge_by_name(name)
        if found:
            return found
        return self._json(
            "POST",
            "/api/v1/knowledge/create",
            json={"name": name, "description": description, "access_grants": []},
        )

    def knowledge_file_names(self, kid: str) -> set[str]:
        data = self._json("GET", f"/api/v1/knowledge/{kid}/files")
        items = data.get("items", data) if isinstance(data, dict) else data
        return {f.get("filename") or f.get("meta", {}).get("name") for f in items}

    def upload_file(self, path: Path) -> dict:
        with path.open("rb") as fh:
            return self._json(
                "POST",
                "/api/v1/files/",
                files={"file": (path.name, fh, "application/pdf")},
                params={"process": "true", "process_in_background": "false"},
            )

    def add_to_knowledge(self, kid: str, file_id: str) -> None:
        self._json("POST", f"/api/v1/knowledge/{kid}/file/add", json={"file_id": file_id})

    # Models ---------------------------------------------------------------------
    def base_model_ids(self) -> set[str]:
        data = self._json("GET", "/api/models")
        return {m["id"] for m in data.get("data", [])}

    def upsert_model(self, form: dict[str, Any]) -> None:
        exists = self.http.get("/api/v1/models/model", params={"id": form["id"]}).status_code == 200
        if exists:
            self._json("POST", "/api/v1/models/model/update", json=form)
        else:
            self._json("POST", "/api/v1/models/create", json=form)
