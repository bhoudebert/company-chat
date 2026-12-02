# claude-bridge

Python, in `services/claude-bridge/`. The repository-wide rules (branches, Conventional Commits, tests, what to ask before
doing) are in the root `AGENTS.md`; this file adds what is specific to this component.

## Commands (run from this folder)

```
uv sync      # set up
uv run pytest       # tests
uv run ruff check .       # lint
uv run ruff format .     # format
uv run ruff check . && uv run ruff format --check . && uv run pytest    # the gate: it must pass before you push
```

## Conventions

<!-- What a newcomer would get wrong in this component: layering, error handling, naming, what must never be done. -->

- Commit scope: `claude-bridge`.
- Keep this component's tests next to its code; never call a paid or external service for real.
