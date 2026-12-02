# claude-bridge

A small OpenAI-compatible server (`GET /v1/models`, `POST /v1/chat/completions`, streamed or not) that answers with Claude
through the [Claude Agent SDK](https://github.com/anthropics/claude-agent-sdk-python). Open WebUI adds it as an "OpenAI API"
connection.

Claude runs chat-only: no tools, no filesystem settings, one turn per request. Earlier turns are replayed as a transcript.

## Configuration (environment)

| Variable | Default | Meaning |
| --- | --- | --- |
| `CLAUDE_CODE_OAUTH_TOKEN` | none | Subscription token, from `claude setup-token`. |
| `ANTHROPIC_API_KEY` | none | API key: use it instead of the token for anything shared with colleagues. |
| `BRIDGE_API_KEY` | empty (no auth) | Bearer key Open WebUI must send. |
| `BRIDGE_MODELS` | `claude-sonnet-5-5,claude-haiku-5-5` | Models listed and accepted. |
| `BRIDGE_PORT` | `8787` | Listening port. |
| `BRIDGE_CLI_PATH` | bundled CLI | Path to a `claude` binary (needed on NixOS hosts, where the bundled one cannot run). |

## Run outside Docker

```sh
uv sync
BRIDGE_CLI_PATH=$(which claude) uv run claude-bridge
```
