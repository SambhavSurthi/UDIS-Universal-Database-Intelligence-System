"""Audit event ORM model + writer.

Audit rows record who asked, which project was used, the policy/execution outcome,
and latency — without secrets, tokens, or raw sensitive result rows (PRD §12).
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import StrEnum

from sqlalchemy import JSON, BigInteger, DateTime, ForeignKey, Integer, String
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, utcnow


class AuditEventType(StrEnum):
    PROJECT_CREATED = "project_created"
    PROJECT_UPDATED = "project_updated"
    SOURCE_REGISTERED = "source_registered"
    SOURCE_ACTIVATED = "source_activated"
    SOURCE_DISABLED = "source_disabled"
    POLICY_UPDATED = "policy_updated"
    CHAT_REQUEST = "chat_request"
    AUTH_FAILURE = "auth_failure"


class AuditEvent(Base):
    __tablename__ = "audit_events"

    # BigInteger on PostgreSQL, INTEGER on SQLite (which only auto-increments INTEGER PKs).
    id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True
    )
    project_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("projects.id", ondelete="SET NULL"), index=True
    )
    user_id: Mapped[str] = mapped_column(String(200), index=True, nullable=False)
    event_type: Mapped[str] = mapped_column(String(40), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    detail: Mapped[dict[str, object]] = mapped_column(JSON, nullable=False, default=dict)
    latency_ms: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utcnow, index=True
    )


async def record_audit_event(
    db: AsyncSession,
    *,
    user_id: str,
    event_type: AuditEventType,
    status: str,
    project_id: uuid.UUID | None = None,
    detail: dict[str, object] | None = None,
    latency_ms: int | None = None,
) -> AuditEvent:
    event = AuditEvent(
        project_id=project_id,
        user_id=user_id,
        event_type=event_type,
        status=status,
        detail=detail or {},
        latency_ms=latency_ms,
    )
    db.add(event)
    await db.flush()
    return event
