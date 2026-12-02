# Company Chat

Internal company assistant: Open WebUI with RAG over company documents, a Claude or local Ollama backend, and a scope guardrail.

## Status

<!-- Experimental, beta, stable? What works, what does not yet. -->

## Getting started

| Component | Path | Stack | Quality gate |
| --------- | ---- | ----- | ------------ |
| `claude-bridge` | `services/claude-bridge` | Python | `uv run ruff check . && uv run ruff format --check . && uv run pytest` |
| `owui` | `owui` | Python | `uv run ruff check . && uv run ruff format --check . && uv run pytest` |

```bash
sh scripts/setup-hooks.sh
sh scripts/quality.sh                # the gate of every component
sh scripts/quality.sh --changed      # only the components this branch changed

# claude-bridge: Python, in services/claude-bridge/
(cd services/claude-bridge && uv sync)   # set up
(cd services/claude-bridge && uv run pytest)   # tests
(cd services/claude-bridge && uv run ruff check . && uv run ruff format --check . && uv run pytest)   # gate

# owui: Python, in owui/
(cd owui && uv sync)   # set up
(cd owui && uv run pytest)   # tests
(cd owui && uv run ruff check . && uv run ruff format --check . && uv run pytest)   # gate
```
<!-- A minimal example of use, with its real output. -->

## Documentation

- [Contributing](CONTRIBUTING.md): the workflow from idea to release, commits, checks.
- [Engineering](docs/ENGINEERING.md): how it is built.
- [How it evolves](docs/EVOLVING.md): the path every change follows.
- [Decision records](docs/adr/README.md): why it is shaped this way.
- [Roadmap](ROADMAP.md)
- [Security](SECURITY.md) · [Support](SUPPORT.md) · [Code of conduct](CODE_OF_CONDUCT.md)

## Working with coding agents

`AGENTS.md` is the single source of the rules for Claude Code, Codex, Gemini CLI, GitHub Copilot and other agents;
`CLAUDE.md`, `GEMINI.md` and `.github/copilot-instructions.md` point to it.

## Licence

MIT, see [LICENSE](LICENSE).
