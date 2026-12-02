# Roadmap

Ideas, not promises. When an idea is done, remove it and record what was learnt; when one is added, say who it is for and
when it would be used. An idea that cannot be described in those terms is not ready to build.

## Next

- Run the live Claude path end to end once a token is set (the bridge is unit-tested, not yet called for real).
- Per-group access: one knowledge collection per department, assistants granted to Open WebUI groups.

## Later

- SSO (OIDC) instead of local accounts, for a real company deployment.
- Usage quotas per user on the Claude assistant, on top of the guard.
- Hybrid search with a reranker when the document set grows.

## Not now

- `qwen3:0.6b` as guard classifier: it judged every message in scope (0 refusals on the eval set).
- Open WebUI Pipelines container for the guard: a Filter function does the same with one container less.
