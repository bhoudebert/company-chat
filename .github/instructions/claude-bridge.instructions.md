---
applyTo: "services/claude-bridge/**"
---

# claude-bridge (Python)

- Lives in `services/claude-bridge/`. Run its commands from that folder; the gate is `ruff check . && ruff format --check . && uv run pytest`.
- Commit scope: `claude-bridge`. Repository-wide rules are in `AGENTS.md`.
- Tests: `uv run pytest`.
- Lint: `ruff check .`.
- Format: `ruff format .`.
- Keep its tests next to its code; never call a paid or external service for real.
