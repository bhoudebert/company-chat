# Security

## Secrets

Keys and tokens live in environment variables or an untracked `.env`, never in the repository. `.env` is git-ignored;
commit an `.env.example` with the names and no values. If a secret is ever committed, treat it as leaked: revoke it, then
remove it from the history.

## What this project reaches

- **Open WebUI** on port 3080 (`OPEN_WEBUI_PORT`); bound to 127.0.0.1 with `compose.hostnet.yaml`. Accounts need an
  admin's approval. Its data (users, chats, uploaded files, vectors) is in the `open-webui` Docker volume.
- **Ollama** on the host (11434): embeddings, the guard's classifier, background tasks and the local assistant.
- **claude-bridge** on 127.0.0.1:8787, protected by `BRIDGE_API_KEY`; it calls Anthropic's API with
  `CLAUDE_CODE_OAUTH_TOKEN` or `ANTHROPIC_API_KEY`. Claude runs without tools or filesystem access.
- Secrets in `.env`: `WEBUI_SECRET_KEY`, `ADMIN_PASSWORD`, `BRIDGE_API_KEY`, the Claude token or key.
- Prompts and retrieved document excerpts sent to the Claude assistant leave the machine; the local assistant keeps
  everything on the host. Do not index Confidential or Restricted documents in a collection the Claude assistant uses.

## Reporting a vulnerability

Open a private security advisory on the repository (Security tab, "Report a vulnerability"), or contact the maintainer
directly. Please do not open a public issue for a vulnerability. Expect an answer within a few days.

## Supported versions

The latest release receives fixes.
