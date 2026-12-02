"""
title: Scope Guard
author: company-chat
version: 0.1.0
description: Refuses requests outside the company's professional scope before they reach the model.
  A deny list catches the obvious cases for free; a small local model classifies the rest.
"""

# This file is an Open WebUI Filter function: it is uploaded as is by `owui seed` and must stay a
# single, self-contained module (Open WebUI loads it from its source text).

from __future__ import annotations

import json
import re
from typing import Any

import httpx
from pydantic import BaseModel, Field

DEFAULT_SCOPE = (
    "Questions an employee asks at work: company policies, HR, pay, benefits, leave, expenses, "
    "business travel (hotels, trains, flights, meal limits), IT and security, devices, internal "
    "tools, onboarding, offices and sites, processes, projects, customers, products, engineering, "
    "writing or reviewing professional documents, emails and code, and general professional "
    "knowledge that helps do the job."
)

DEFAULT_DENY = (
    r"\b(netflix|disney\+|prime video|what (should|can) i watch|movie|film|series to watch|"
    r"tv show|recipe|horoscope|lottery|dating|tinder|video game|playstation|xbox|"
    r"football score|bet(ting)? on|celebrity|gossip)\b"
)

DEFAULT_REFUSAL = (
    "🚫 This assistant is reserved for work-related questions (company policies, IT, HR, "
    "projects, professional writing...). Your request looks out of scope, so it was not sent to "
    "the model. If you think this is a mistake, rephrase it with its work context."
)

CLASSIFIER_PROMPT = """Decide whether a message sent to an internal company assistant is in scope.

In scope: {scope}
Also in scope: greetings, thanks, and short follow-ups to the previous answer (e.g. "shorter
please", "translate it into French", "and for contractors?").

Out of scope: personal entertainment (movies, series, games, sports results), recipes, dating,
gossip, shopping for personal items, horoscopes, and anything unrelated to work.

A question that could be about company rules (limits, allowances, rights, procedures) is in scope,
even if it mentions hotels, food, family or travel. When unsure, answer in scope: a wrongly
blocked colleague costs more than one off-topic answer.

Previous assistant message (may be empty): {previous}

Message to classify: {message}

Answer with JSON only: {{"in_scope": true|false, "reason": "<at most 12 words>"}}"""


class OutOfScope(Exception):
    """Raised from inlet: Open WebUI stops the request and shows the message in the chat."""


def last_text(messages: list[dict[str, Any]], role: str) -> str:
    for message in reversed(messages):
        if message.get("role") == role:
            content = message.get("content")
            if isinstance(content, list):
                return " ".join(
                    p.get("text", "")
                    for p in content
                    if isinstance(p, dict) and p.get("type") == "text"
                )
            return content or ""
    return ""


def parse_verdict(raw: str) -> bool | None:
    """True / False from the classifier's JSON, None when it cannot be read."""
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        return None
    try:
        value = json.loads(match.group(0)).get("in_scope")
    except (json.JSONDecodeError, AttributeError):
        return None
    return value if isinstance(value, bool) else None


class Filter:
    class Valves(BaseModel):
        priority: int = Field(default=0, description="Lower runs first: keep the guard first.")
        enabled: bool = Field(default=True)
        ollama_url: str = Field(default="http://host.docker.internal:11434")
        model: str = Field(default="qwen3:8b", description="Local classifier model.")
        scope: str = Field(default=DEFAULT_SCOPE, description="What counts as in scope.")
        deny_pattern: str = Field(
            default=DEFAULT_DENY, description="Regex (case-insensitive) refused without a model."
        )
        refusal_message: str = Field(default=DEFAULT_REFUSAL)
        fail_open: bool = Field(
            default=True, description="Let the request through when the classifier is down."
        )
        exempt_roles: str = Field(default="", description="Comma-separated roles, e.g. admin.")
        timeout_seconds: float = Field(default=20.0)

    def __init__(self) -> None:
        self.valves = self.Valves()

    async def classify(self, message: str, previous: str) -> bool | None:
        prompt = CLASSIFIER_PROMPT.format(
            scope=self.valves.scope, previous=previous[:500], message=message[:2000]
        )
        payload = {
            "model": self.valves.model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "think": False,
            "format": "json",
            "options": {"temperature": 0},
        }
        async with httpx.AsyncClient(timeout=self.valves.timeout_seconds) as client:
            res = await client.post(f"{self.valves.ollama_url.rstrip('/')}/api/chat", json=payload)
            res.raise_for_status()
            return parse_verdict(res.json().get("message", {}).get("content", ""))

    async def inlet(self, body: dict, __user__: dict | None = None, __event_emitter__=None) -> dict:
        if not self.valves.enabled:
            return body
        exempt = {r.strip() for r in self.valves.exempt_roles.split(",") if r.strip()}
        if __user__ and __user__.get("role") in exempt:
            return body

        messages = body.get("messages") or []
        message = last_text(messages, "user").strip()
        if not message:
            return body

        if self.valves.deny_pattern and re.search(self.valves.deny_pattern, message, re.I):
            raise OutOfScope(self.valves.refusal_message)

        if __event_emitter__:
            await __event_emitter__(
                {"type": "status", "data": {"description": "Checking scope…", "done": False}}
            )
        try:
            verdict = await self.classify(message, last_text(messages, "assistant"))
        except Exception:
            verdict = None
        if __event_emitter__:
            await __event_emitter__({"type": "status", "data": {"description": "", "done": True}})

        if verdict is False or (verdict is None and not self.valves.fail_open):
            raise OutOfScope(self.valves.refusal_message)
        return body
