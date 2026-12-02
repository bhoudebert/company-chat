# 4. Open WebUI configured as code, Claude behind an OpenAI-compatible bridge

Date: 2026-12-02

## Status

Accepted

## Context

We want an internal company chat with RAG over company documents, a guard that keeps it professional (tokens are scarce),
and the choice of Claude or a local model. Open WebUI covers the chat, accounts and RAG, but it is usually configured by
hand in its admin UI, and it only speaks to Ollama and OpenAI-compatible APIs.

## Decision

- Run Open WebUI unmodified (pinned image) and configure it as code: environment in `compose.yaml`/`.env`, everything
  else (functions, knowledge bases, assistants) applied by the idempotent `owui seed` through its admin API.
- Reach Claude through `claude-bridge`, a small OpenAI-compatible server on the Claude Agent SDK, chat-only.
- Implement the guard as an Open WebUI Filter function (deny list, then a local classifier), global, so it runs before
  every model, local or Claude.
- Keep optional parts as stacked Compose files (`compose.claude.yaml`, `compose.hostnet.yaml`).

## Consequences

- A fresh machine gets the same setup with `make env up seed`; admin-UI changes are allowed but not reproduced.
- The bridge replays earlier turns as a transcript (one SDK call per message) and supports text only.
- The guard costs one local-model call per message (~0.2 s warm) and can wrongly refuse; `owui/evals` measures it.
- A personal Claude subscription token is fine for a demo; a shared deployment should use an API key.
