"""OpenAI-compatible HTTP surface: GET /v1/models, POST /v1/chat/completions (streamed or not)."""

from __future__ import annotations

import json
import secrets
import time
import uuid
from collections.abc import AsyncIterator
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse

from .backend import Backend, ClaudeAgentBackend
from .config import Settings
from .convert import to_conversation


def create_app(settings: Settings | None = None, backend: Backend | None = None) -> FastAPI:
    settings = settings or Settings()
    backend = backend or ClaudeAgentBackend(settings)
    app = FastAPI(title="claude-bridge")

    def authorize(request: Request) -> None:
        if not settings.api_key:
            return
        header = request.headers.get("authorization", "")
        token = header.removeprefix("Bearer ").strip()
        if not secrets.compare_digest(token, settings.api_key):
            raise HTTPException(status_code=401, detail="invalid API key")

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/v1/models", dependencies=[Depends(authorize)])
    async def models() -> dict[str, Any]:
        return {
            "object": "list",
            "data": [
                {"id": m, "object": "model", "created": 0, "owned_by": "anthropic"}
                for m in settings.models
            ],
        }

    @app.post("/v1/chat/completions", dependencies=[Depends(authorize)])
    async def chat(request: Request):
        body = await request.json()
        model = body.get("model") or settings.models[0]
        if model not in settings.models:
            raise HTTPException(status_code=404, detail=f"unknown model: {model}")
        try:
            conversation = to_conversation(body.get("messages") or [])
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        completion_id = f"chatcmpl-{uuid.uuid4().hex}"
        created = int(time.time())

        if body.get("stream"):
            return StreamingResponse(
                _sse(backend.stream(conversation, model), completion_id, created, model),
                media_type="text/event-stream",
            )

        text = "".join([chunk async for chunk in backend.stream(conversation, model)])
        return JSONResponse(
            {
                "id": completion_id,
                "object": "chat.completion",
                "created": created,
                "model": model,
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": text},
                        "finish_reason": "stop",
                    }
                ],
            }
        )

    return app


def _chunk(completion_id: str, created: int, model: str, delta: dict, finish: str | None) -> str:
    payload = {
        "id": completion_id,
        "object": "chat.completion.chunk",
        "created": created,
        "model": model,
        "choices": [{"index": 0, "delta": delta, "finish_reason": finish}],
    }
    return f"data: {json.dumps(payload)}\n\n"


async def _sse(
    chunks: AsyncIterator[str], completion_id: str, created: int, model: str
) -> AsyncIterator[str]:
    yield _chunk(completion_id, created, model, {"role": "assistant"}, None)
    try:
        async for text in chunks:
            if text:
                yield _chunk(completion_id, created, model, {"content": text}, None)
    except Exception as exc:  # surface the error in the chat instead of cutting the stream
        yield _chunk(
            completion_id, created, model, {"content": f"\n\n[claude-bridge error: {exc}]"}, None
        )
    yield _chunk(completion_id, created, model, {}, "stop")
    yield "data: [DONE]\n\n"
