# Company Chat

Internal company assistant: Open WebUI with RAG over company documents, a Claude or local Ollama backend, and a scope guardrail.

## Status

Demo / experimental. Works and verified on a local machine: Open WebUI with the local backend (Ollama), RAG over the
handbook PDFs with citations, and the scope guard refusing off-topic requests. The Claude backend is built and unit-tested;
its live call needs your Claude token (see below).

## What you get

- **Open WebUI**, configured as code (`compose.yaml`, `.env`): no click-ops, `make seed` is idempotent.
- **RAG** over `knowledge/<collection>/*.pdf`, embedded with Ollama (`embeddinggemma`) into Open WebUI's built-in vector store.
  Sample content: five policies of the fictional *Northwind Robotics* (handbook, leave, expenses, IT security, onboarding).
- **Two assistants**: *Company Assistant (local)* on Ollama, *Company Assistant (Claude)* through `claude-bridge`.
- **Scope Guard**, a global Open WebUI filter that runs before any model: a regex deny list (free), then a local classifier
  (`qwen3:8b`, ~0.2 s warm). Off-topic requests ("what can I watch tonight?") are refused and never reach Claude.
- **Token economy**: titles and other background tasks run on a local model; tags, follow-ups and autocomplete are off.

```
browser ──> Open WebUI ──> Scope Guard (filter) ──refused──> 🚫 message
                              │ in scope
                              ├─> RAG: Ollama embeddings + vector store ──> context + citations
                              └─> model: Ollama (local)  or  claude-bridge ──> Claude Agent SDK
```

## Run it

Needs Docker with Compose, Ollama on the host, and (optionally) Nix.

```bash
nix develop                 # or install uv, ruff, make yourself
make env                    # .env with random secrets; the admin password is inside
make models                 # pull embeddinggemma and qwen3:8b into Ollama
make up                     # Open WebUI on http://localhost:3080
make seed                   # guard, knowledge base, assistants
```

Sign in with `ADMIN_EMAIL` / `ADMIN_PASSWORD` from `.env`. New accounts wait for an admin's approval (`DEFAULT_USER_ROLE`).

### Claude backend (module)

1. Get a token with your work Claude config: `CLAUDE_CONFIG_DIR=~/.claude-atecna claude setup-token`, put it in `.env` as
   `CLAUDE_CODE_OAUTH_TOKEN` (or set `ANTHROPIC_API_KEY` instead; prefer an API key for anything shared with colleagues,
   a personal subscription is meant for personal use).
2. `make claude-on && make up && make seed`: the *Company Assistant (Claude)* preset appears.

### Modules

Compose files are stacked through `COMPOSE_FILE` in `.env`:

| File | Adds |
| --- | --- |
| `compose.yaml` | Open WebUI on the host's Ollama (always) |
| `compose.claude.yaml` | `claude-bridge`, registered as an OpenAI connection |
| `compose.hostnet.yaml` | Open WebUI on the host network, for hosts whose firewall blocks containers from the host's Ollama (NixOS by default). Set `OLLAMA_BASE_URL=http://127.0.0.1:11434` and `BRIDGE_URL=http://127.0.0.1:8787/v1`. The cleaner alternative on NixOS is opening 11434 to Docker bridges in the firewall. |

Everything else is data: add PDFs (or Markdown rendered by `make pdfs`) under `knowledge/<collection>/` and declare the
collection in `owui/presets/knowledge.json`; add an assistant in `owui/presets/models.json`; add a filter or action in
`owui/functions/` and `owui/presets/functions.json`; tune the guard's valves (scope, deny list, model) in
`functions.json` or in the admin UI. Then `make seed`.

## Getting started

| Component | Path | Stack | Quality gate |
| --------- | ---- | ----- | ------------ |
| `claude-bridge` | `services/claude-bridge` | Python | `ruff check . && ruff format --check . && uv run pytest` |
| `owui` | `owui` | Python | `ruff check . && ruff format --check . && uv run pytest` |

```bash
sh scripts/setup-hooks.sh
sh scripts/quality.sh                # the gate of every component
sh scripts/quality.sh --changed      # only the components this branch changed

# claude-bridge: Python, in services/claude-bridge/
(cd services/claude-bridge && uv sync)   # set up
(cd services/claude-bridge && uv run pytest)   # tests
(cd services/claude-bridge && ruff check . && ruff format --check . && uv run pytest)   # gate

# owui: Python, in owui/
(cd owui && uv sync)   # set up
(cd owui && uv run pytest)   # tests
(cd owui && ruff check . && ruff format --check . && uv run pytest)   # gate
```

Real answers from the local assistant (`qwen3:8b`, warm):

```
Q: How many days of paid leave do I get?
A: As a full-time employee, you are entitled to 27 working days of paid annual leave per calendar year [1].
Q: What is the hotel limit in Paris?
A: The hotel limit in Paris is 180 € per night [1].
Q: What can I watch tonight?
A: 🚫 This assistant is reserved for work-related questions (company policies, IT, HR, projects, professional
   writing...). Your request looks out of scope, so it was not sent to the model. ...
```

`cd owui && uv run python evals/guard_eval.py` measures the guard on labelled cases (22/22 with `qwen3:8b`; `qwen3:0.6b`
lets everything through, so do not use it).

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
