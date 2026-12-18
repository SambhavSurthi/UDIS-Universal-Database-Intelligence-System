"""Aggregate module: importing it registers every ORM model on Base.metadata.

Alembic's env.py imports this module so autogenerate sees the full schema.
"""

from __future__ import annotations

from app.audit.models import AuditEvent, AuditEventType
from app.policy.models import Policy
from app.registry.models import (
    DataSource,
    DataSourceEngine,
    DataSourceStatus,
    Project,
    ProjectStatus,
)
from app.schema.models import SyncState
from app.semantic.models import GlossaryTerm
from app.sessions.models import Session

__all__ = [
    "AuditEvent",
    "AuditEventType",
    "DataSource",
    "DataSourceEngine",
    "DataSourceStatus",
    "GlossaryTerm",
    "Policy",
    "Project",
    "ProjectStatus",
    "Session",
    "SyncState",
]
