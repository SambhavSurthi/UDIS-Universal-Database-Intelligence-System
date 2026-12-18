"""Per-source schema synchronization state (PRD §8.6). Used by the P3 sync scheduler."""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class SyncState(Base):
    __tablename__ = "sync_state"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    source_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("data_sources.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    last_success: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    fingerprint: Mapped[str | None] = mapped_column(String(64))
    errors: Mapped[list[object]] = mapped_column(JSON, nullable=False, default=list)
    next_sync_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
