"""Turn an OpenAI chat request into what the Claude Agent SDK takes: system prompt + prompt."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Conversation:
    system_prompt: str | None
    prompt: str


def content_text(content: Any) -> str:
    """Text of an OpenAI message content: a string or a list of parts (non-text parts dropped)."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            part.get("text", "")
            for part in content
            if isinstance(part, dict) and part.get("type") == "text"
        )
    return str(content)


def to_conversation(messages: list[dict[str, Any]]) -> Conversation:
    """Collapse OpenAI messages into a system prompt and a single prompt.

    The SDK runs one turn per call, so earlier turns are replayed as a transcript. A request with a
    single user message is passed as is, which keeps the common case cheap.
    """
    system_parts = [
        content_text(m.get("content")) for m in messages if m.get("role") in ("system", "developer")
    ]
    turns = [m for m in messages if m.get("role") in ("user", "assistant")]
    if not turns or turns[-1].get("role") != "user":
        raise ValueError("the last message must come from the user")

    system_prompt = "\n\n".join(p for p in system_parts if p.strip()) or None

    if len(turns) == 1:
        return Conversation(system_prompt, content_text(turns[0].get("content")))

    lines = ["<conversation>"]
    for turn in turns[:-1]:
        speaker = "User" if turn["role"] == "user" else "Assistant"
        lines.append(f"{speaker}: {content_text(turn.get('content'))}")
    lines.append("</conversation>")
    lines.append("")
    lines.append("Reply to this latest user message, using the conversation above as context:")
    lines.append(content_text(turns[-1].get("content")))
    return Conversation(system_prompt, "\n".join(lines))
