"""Policy API schemas. The P4 policy engine enforces these rows in deterministic code."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PolicyScope(BaseModel):
    allowed_objects: list[str] = Field(default_factory=list)
    denied_objects: list[str] = Field(default_factory=list)
    row_limit: int = Field(default=500, ge=1, le=100_000)
    max_execution_ms: int = Field(default=10_000, ge=100, le=600_000)


class PolicyPut(BaseModel):
    scope: PolicyScope


class PolicyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    scope: PolicyScope
    created_at: datetime
    updated_at: datetime
