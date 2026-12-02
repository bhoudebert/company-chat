import json

from fastapi.testclient import TestClient

from claude_bridge.app import create_app
from claude_bridge.config import Settings


class FakeBackend:
    def __init__(self, chunks):
        self.chunks = chunks
        self.calls = []

    async def stream(self, conversation, model):
        self.calls.append((conversation, model))
        for chunk in self.chunks:
            yield chunk


def client(chunks=("Hello", " world"), api_key="secret"):
    settings = Settings(api_key=api_key, models=["claude-test"], workdir="/tmp", cli_path=None)
    backend = FakeBackend(list(chunks))
    return TestClient(create_app(settings, backend)), backend


AUTH = {"Authorization": "Bearer secret"}
BODY = {"model": "claude-test", "messages": [{"role": "user", "content": "hi"}]}


def test_models_requires_the_key():
    c, _ = client()
    assert c.get("/v1/models").status_code == 401
    assert c.get("/v1/models", headers=AUTH).json()["data"][0]["id"] == "claude-test"


def test_completion_joins_the_stream():
    c, backend = client()
    res = c.post("/v1/chat/completions", json=BODY, headers=AUTH)
    assert res.status_code == 200
    assert res.json()["choices"][0]["message"]["content"] == "Hello world"
    assert backend.calls[0][1] == "claude-test"


def test_streaming_emits_openai_chunks():
    c, _ = client()
    res = c.post("/v1/chat/completions", json={**BODY, "stream": True}, headers=AUTH)
    events = [line[6:] for line in res.text.splitlines() if line.startswith("data: ")]
    assert events[-1] == "[DONE]"
    texts = [json.loads(e)["choices"][0]["delta"].get("content", "") for e in events[:-1]]
    assert "".join(texts) == "Hello world"


def test_unknown_model_is_rejected():
    c, _ = client()
    res = c.post("/v1/chat/completions", json={**BODY, "model": "gpt-4"}, headers=AUTH)
    assert res.status_code == 404
