"""Chat API contract (PRD §11.1/§11.2).

P1 ships the verified response shape and tenant-scoped route; the query pipeline
behind it lands in P4/P5.
"""

from __future__ import annotations

import time
import uuid
from datetime import datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.audit.models import AuditEventType, record_audit_event
from app.auth.deps import project_access
from app.auth.models import AuthContext
from app.db.session import get_session
from app.registry.models import Project, ProjectStatus

router = APIRouter(prefix="/v1", tags=["chat"])


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=200)
    message: str = Field(min_length=1, max_length=8000)
    locale: str = Field(default="en-US", max_length=20)


class ChatData(BaseModel):
    columns: list[str]
    rows: list[list[object]]
    returned_count: int
    total_count: int
    has_more: bool


class ChatProvenance(BaseModel):
    source_id: str
    executed_at: datetime
    schema_snapshot_id: str


class ChatResponse(BaseModel):
    status: Literal["success", "clarification", "denied", "not_implemented", "error"]
    message: str
    data: ChatData | None = None
    warnings: list[str] = Field(default_factory=list)
    suggestions: list[str] | None = None
    visualization: dict[str, object] | None = None
    provenance: ChatProvenance | None = None


@router.post("/projects/{project_id}/chat", response_model=ChatResponse)
async def chat(
    project_id: uuid.UUID,
    payload: ChatRequest,
    ctx: Annotated[AuthContext, Depends(project_access)],
    db: Annotated[AsyncSession, Depends(get_session)],
) -> ChatResponse:
    start = time.perf_counter()
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    if project.status == ProjectStatus.DISABLED:
        raise HTTPException(status_code=403, detail="Project is disabled")

    await record_audit_event(
        db,
        user_id=ctx.user_id,
        event_type=AuditEventType.CHAT_REQUEST,
        status="not_implemented",
        project_id=project.id,
        detail={"session_id": payload.session_id},
        latency_ms=int((time.perf_counter() - start) * 1000),
    )
    await db.commit()

    return ChatResponse(
        status="not_implemented",
        message=(
            "The UDIS query pipeline has not been implemented yet; it lands in P4 "
            "(query intelligence) and P5 (conversation & results)."
        ),
        warnings=["query pipeline not implemented"],
    )
