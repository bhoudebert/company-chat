# claude-bridge

Python, in `services/claude-bridge/`. The repository-wide rules (branches, Conventional Commits, tests, what to ask before
doing) are in the root `AGENTS.md`; this file adds what is specific to this component.

## Commands (run from this folder)

```
uv sync      # set up
uv run pytest       # tests
ruff check .       # lint
ruff format .     # format
ruff check . && ruff format --check . && uv run pytest    # the gate: it must pass before you push
```

## Conventions

- `convert.py` (pure, OpenAI → prompt), `backend.py` (the only code touching the SDK), `app.py` (HTTP). Tests use a fake
  backend: never call Claude in a test.
- Claude runs chat-only: `tools=[]`, `setting_sources=[]`, `max_turns=1`. Do not give it tools or a filesystem.
- Errors during a stream are sent as text in the stream, then `[DONE]`: Open WebUI shows them instead of hanging.
- The SDK's bundled CLI is a generic-linux binary: it runs in the container, not on a NixOS host (`BRIDGE_CLI_PATH`).

- Commit scope: `claude-bridge`.
- Keep this component's tests next to its code; never call a paid or external service for real.
