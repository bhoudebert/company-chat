---
applyTo: "services/claude-bridge/**"
---

# claude-bridge (Python)

- Lives in `services/claude-bridge/`. Run its commands from that folder; the gate is `uv run ruff check . && uv run ruff format --check . && uv run pytest`.
- Commit scope: `claude-bridge`. Repository-wide rules are in `AGENTS.md`.
- Tests: `uv run pytest`.
- Lint: `uv run ruff check .`.
- Format: `uv run ruff format .`.
- Keep its tests next to its code; never call a paid or external service for real.
