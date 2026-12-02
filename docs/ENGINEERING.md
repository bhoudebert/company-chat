# Engineering

How Company Chat is built. Keep this page true: update it in the same pull request as an architectural change.

## Overview

Open WebUI is the product; this repository configures it. A chat request goes through the **Scope Guard** filter (global,
first), then Open WebUI's RAG (the assistant's knowledge collection, legacy mode: excerpts injected in the prompt with
citations), then the model: Ollama directly, or `claude-bridge`, an OpenAI-compatible server that calls Claude through the
Claude Agent SDK. `owui seed` installs the guard, builds the knowledge bases from `knowledge/` and creates the assistants
through Open WebUI's admin API.

```
make seed ──> Open WebUI API: functions, knowledge (PDF upload + embedding), model presets

user ──> Open WebUI ──> Scope Guard ──> RAG (Ollama embeddings, Chroma) ──> Ollama | claude-bridge ──> Claude
                         └─ deny regex, then qwen3:8b classifier; refusal = 400 with a message, no model call
```

## Layout

| Component | Path | Stack | Quality gate |
| --------- | ---- | ----- | ------------ |
| `claude-bridge` | `services/claude-bridge` | Python | `ruff check . && ruff format --check . && uv run pytest` |
| `owui` | `owui` | Python | `ruff check . && ruff format --check . && uv run pytest` |

Shared rules, hooks and CI live at the root; each component owns its code, tests, dependencies and toolchain pin. `docs/`
holds this page, the workflow (EVOLVING.md) and the decision records (adr/).

## Key decisions

The reasons live in [`docs/adr/`](adr/README.md). The ones that shape everything else:

- [0001](adr/0001-record-architecture-decisions.md) Record architecture decisions
- [0002](adr/0002-conventional-commits-and-automated-releases.md) Conventional Commits and automated releases
- [0003](adr/0003-one-agent-instruction-file.md) One agent instruction file for every agent
- [0004](adr/0004-open-webui-configured-as-code.md) Open WebUI configured as code, Claude behind a bridge

## Rules the code enforces

| Rule | Enforced by |
| --- | --- |
| Off-topic requests never reach a model | `scope_guard` filter, global, priority 0 (`owui/functions/scope_guard.py`, tests) |
| Claude has no tools, no filesystem settings, one turn | `ClaudeAgentOptions` in `claude-bridge/backend.py` |
| Only Open WebUI calls the bridge | `BRIDGE_API_KEY` bearer check; port bound to 127.0.0.1 |
| Background tasks never use Claude | `TASK_MODEL_EXTERNAL` set to a local model in `compose.yaml` |
| Users pick an assistant, not a raw model | base models are registered with `meta.hidden` (UI only: still callable through the API, where the guard still applies) |
| Answers come from the documents | system prompt (`owui/presets/system-prompt.md`): a wish, checked by hand only |

## Quality gate

`sh scripts/quality.sh` runs everything CI runs. The pull request checks are required on `main`.

## External services

| Service | Used for | When it fails |
| --- | --- | --- |
| Ollama (host) | embeddings, guard, tasks, local assistant | guard fails open by default (`fail_open` valve); indexing and local chat fail |
| Anthropic, through the Claude Agent SDK | Claude assistant | the error text is streamed into the chat |
