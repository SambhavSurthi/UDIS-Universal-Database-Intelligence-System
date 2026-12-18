"""Registry API schemas (Pydantic v2 — unknown fields rejected)."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.registry.models import DataSourceEngine, DataSourceStatus, ProjectStatus


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    status: ProjectStatus | None = None


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    status: ProjectStatus
    configuration_version: int
    created_at: datetime
    updated_at: datetime


class DataSourceCreate(BaseModel):
    engine: DataSourceEngine
    endpoint_ref: str = Field(min_length=1, max_length=500)
    database_name: str | None = Field(default=None, max_length=120)
    capabilities: dict[str, object] = Field(default_factory=dict)
    secret_ref: str = Field(min_length=1, max_length=500)


class DataSourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    engine: DataSourceEngine
    endpoint_ref: str
    database_name: str | None
    capabilities: dict[str, object]
    secret_ref: str
    status: DataSourceStatus
    created_at: datetime
    updated_at: datetime


class DataSourceStatusOut(BaseModel):
    source_id: uuid.UUID
    engine: DataSourceEngine
    status: DataSourceStatus
    message: str
