"""Auth domain types: verified principal + dev API key config."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from pydantic import BaseModel, Field


@dataclass(frozen=True)
class AuthContext:
    """A verified caller. Populated exclusively from a verified token or dev key —
    never from editable request bodies (PRD §11.1)."""

    user_id: str
    roles: frozenset[str]
    project_id: uuid.UUID | None

    @property
    def is_admin(self) -> bool:
        return "admin" in self.roles


class DevApiKey(BaseModel):
    user_id: str = Field(min_length=1)
    roles: list[str] = Field(default_factory=list)
    project_id: uuid.UUID | None = None
