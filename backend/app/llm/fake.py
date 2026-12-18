"""Deterministic fake provider for tests and offline development.

Deterministic output keeps golden benchmarks reproducible; no network is used.
"""

from __future__ import annotations

from typing import Any

from app.llm.base import LLMMessage, LLMResult, LLMUsage


class FakeProvider:
    name = "fake"

    async def complete(
        self,
        messages: list[LLMMessage],
        *,
        response_format: dict[str, Any] | None = None,
        max_tokens: int = 1024,
    ) -> LLMResult:
        last = messages[-1].content if messages else ""
        prompt_tokens = sum(max(len(message.content) // 4, 1) for message in messages)
        return LLMResult(
            text=f"fake reply to: {last[:200]}",
            finish_reason="stop",
            model="fake-1",
            usage=LLMUsage(prompt_tokens=prompt_tokens, completion_tokens=10),
        )
