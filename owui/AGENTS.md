# owui

Python, in `owui/`. The repository-wide rules (branches, Conventional Commits, tests, what to ask before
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

- `functions/` are uploaded to Open WebUI as source: single file, no import from `company_chat_owui`.
- `presets/*.json` use `${VAR}` from `.env`; an unknown variable is an error, so add new ones to `.env.example`.
- The seed only adds or updates; it never deletes what an admin created by hand.
- Changing the guard's prompt, scope or model: run `uv run python evals/guard_eval.py` and add any wrong case to
  `evals/guard_cases.json`.

- Commit scope: `owui`.
- Keep this component's tests next to its code; never call a paid or external service for real.
