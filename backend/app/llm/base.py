"""LLM provider protocol (PRD §13.2).

Providers are replaceable; no SDK is hard-wired. The LLM drafts language
understanding and query plans — never policy decisions (invariant 1), never
arithmetic (PRD §10).
"""

from __future__ import annotations

from typing import Any, Literal, Protocol

from pydantic import BaseModel, Field


class LLMMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class LLMUsage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0


class LLMResult(BaseModel):
    text: str
    finish_reason: str
    model: str
    usage: LLMUsage = Field(default_factory=LLMUsage)


class LLMProvider(Protocol):
    """A replaceable text-completion provider. Implementations must be stateless
    with respect to conversations (callers pass the full message list)."""

    name: str

    async def complete(
        self,
        messages: list[LLMMessage],
        *,
        response_format: dict[str, Any] | None = None,
        max_tokens: int = 1024,
    ) -> LLMResult: ...
