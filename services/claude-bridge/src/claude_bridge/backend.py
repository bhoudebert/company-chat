"""The Claude side: stream the text of one answer through the Claude Agent SDK."""

from __future__ import annotations

import os
from collections.abc import AsyncIterator
from typing import Protocol

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    StreamEvent,
    TextBlock,
    query,
)

from .config import Settings
from .convert import Conversation


class Backend(Protocol):
    def stream(self, conversation: Conversation, model: str) -> AsyncIterator[str]: ...


class ClaudeError(RuntimeError):
    pass


class ClaudeAgentBackend:
    """A chat-only Claude: no tools, no filesystem settings, one turn per request."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        os.makedirs(settings.workdir, exist_ok=True)

    def _options(self, conversation: Conversation, model: str) -> ClaudeAgentOptions:
        return ClaudeAgentOptions(
            model=model,
            system_prompt=conversation.system_prompt or "",
            tools=[],
            max_turns=1,
            setting_sources=[],
            include_partial_messages=True,
            cwd=self.settings.workdir,
            cli_path=self.settings.cli_path,
        )

    async def stream(self, conversation: Conversation, model: str) -> AsyncIterator[str]:
        streamed = False
        async for message in query(
            prompt=conversation.prompt, options=self._options(conversation, model)
        ):
            if isinstance(message, StreamEvent):
                event = message.event
                delta = event.get("delta") or {}
                if event.get("type") == "content_block_delta" and delta.get("type") == "text_delta":
                    streamed = True
                    yield delta.get("text", "")
            elif isinstance(message, AssistantMessage):
                if message.error:
                    raise ClaudeError(str(message.error))
                if not streamed:  # partial events unavailable: fall back to the whole message
                    for block in message.content:
                        if isinstance(block, TextBlock):
                            yield block.text
            elif isinstance(message, ResultMessage) and message.is_error:
                raise ClaudeError(message.result or message.subtype)
