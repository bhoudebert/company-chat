"""Settings, all from the environment so the container is configured in compose.yaml / .env only."""

from __future__ import annotations

import os
from dataclasses import dataclass, field


def _models_from_env() -> list[str]:
    raw = os.environ.get("BRIDGE_MODELS", "claude-sonnet-5-5,claude-haiku-5-5")
    return [m.strip() for m in raw.split(",") if m.strip()]


@dataclass(frozen=True)
class Settings:
    api_key: str = field(default_factory=lambda: os.environ.get("BRIDGE_API_KEY", ""))
    models: list[str] = field(default_factory=_models_from_env)
    workdir: str = field(
        default_factory=lambda: os.environ.get("BRIDGE_WORKDIR", "/tmp/claude-bridge")
    )
    cli_path: str | None = field(default_factory=lambda: os.environ.get("BRIDGE_CLI_PATH") or None)
