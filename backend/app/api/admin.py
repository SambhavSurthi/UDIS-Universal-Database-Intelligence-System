"""Admin provisioning API (FR-01, FR-02). Requires the admin role; every action is audited."""

from __future__ import annotations

import time
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.audit.models import AuditEventType, record_audit_event
from app.auth.deps import require_admin
from app.auth.models import AuthContext
from app.db.session import get_session
from app.policy.models import Policy
from app.policy.schemas import PolicyOut, PolicyPut
from app.registry.models import DataSource, DataSourceEngine, DataSourceStatus, Project
from app.registry.schemas import (
    DataSourceCreate,
    DataSourceOut,
    DataSourceStatusOut,
    ProjectCreate,
    ProjectOut,
    ProjectUpdate,
)
from app.registry.service import RegistryService

router = APIRouter(prefix="/v1/admin", tags=["admin"])


def _elapsed_ms(start: float) -> int:
    return int((time.perf_counter() - start) * 1000)


@router.post("/projects", response_model=ProjectOut, status_code=201)
async def create_project(
    payload: ProjectCreate,
    ctx: Annotated[AuthContext, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_session)],
) -> Project:
    start = time.perf_counter()
    project = await RegistryService(db).create_project(payload)
    await record_audit_event(
        db,
        user_id=ctx.user_id,
        event_type=AuditEventType.PROJECT_CREATED,
        status="success",
        project_id=project.id,
        detail={"name": project.name},
        latency_ms=_elapsed_ms(start),
    )
    await db.commit()
    return project


@router.get("/projects", response_model=list[ProjectOut])
async def list_projects(
    ctx: Annotated[AuthContext, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_session)],
) -> list[Project]:
    return await RegistryService(db).list_projects()


@router.get("/projects/{project_id}", response_model=ProjectOut)
async def get_project(
    project_id: uuid.UUID,
    ctx: Annotated[AuthContext, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_session)],
) -> Project:
    return await RegistryService(db).get_project(project_id)


@router.patch("/projects/{project_id}", response_model=ProjectOut)
async def update_project(
    project_id: uuid.UUID,
    payload: ProjectUpdate,
    ctx: Annotated[AuthContext, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_session)],
) -> Project:
    start = time.perf_counter()
    project = await RegistryService(db).update_project(project_id, payload)
    await record_audit_event(
        db,
        user_id=ctx.user_id,
        event_type=AuditEventType.PROJECT_UPDATED,
        status="success",
        project_id=project.id,
        detail={"name": project.name, "status": project.status},
        latency_ms=_elapsed_ms(start),
    )
    await db.commit()
    return project


@router.post("/projects/{project_id}/sources", response_model=DataSourceOut, status_code=201)
async def register_source(
    project_id: uuid.UUID,
    payload: DataSourceCreate,
    ctx: Annotated[AuthContext, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_session)],
) -> DataSource:
    start = time.perf_counter()
    source = await RegistryService(db).register_source(project_id, payload)
    await record_audit_event(
        db,
        user_id=ctx.user_id,
        event_type=AuditEventType.SOURCE_REGISTERED,
        status="success",
        project_id=project_id,
        detail={"source_id": str(source.id), "engine": source.engine},
        latency_ms=_elapsed_ms(start),
    )
    await db.commit()
    return source


@router.get("/projects/{project_id}/sources", response_model=list[DataSourceOut])
async def list_sources(
    project_id: uuid.UUID,
    ctx: Annotated[AuthContext, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_session)],
) -> list[DataSource]:
    return await RegistryService(db).list_sources(project_id)


@router.post("/sources/{source_id}/activate", response_model=DataSourceOut)
async def activate_source(
    source_id: uuid.UUID,
    ctx: Annotated[AuthContext, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_session)],
) -> DataSource:
    start = time.perf_counter()
    source = await RegistryService(db).activate_source(source_id)
    await record_audit_event(
        db,
        user_id=ctx.user_id,
        event_type=AuditEventType.SOURCE_ACTIVATED,
        status="success",
        project_id=source.project_id,
        detail={"source_id": str(source.id)},
        latency_ms=_elapsed_ms(start),
    )
    await db.commit()
    return source


@router.post("/sources/{source_id}/disable", response_model=DataSourceOut)
async def disable_source(
    source_id: uuid.UUID,
    ctx: Annotated[AuthContext, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_session)],
) -> DataSource:
    start = time.perf_counter()
    source = await RegistryService(db).disable_source(source_id)
    await record_audit_event(
        db,
        user_id=ctx.user_id,
        event_type=AuditEventType.SOURCE_DISABLED,
        status="success",
        project_id=source.project_id,
        detail={"source_id": str(source.id)},
        latency_ms=_elapsed_ms(start),
    )
    await db.commit()
    return source


@router.get("/sources/{source_id}/status", response_model=DataSourceStatusOut)
async def source_status(
    source_id: uuid.UUID,
    ctx: Annotated[AuthContext, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_session)],
) -> DataSourceStatusOut:
    source = await RegistryService(db).get_source(source_id)
    return DataSourceStatusOut(
        source_id=source.id,
        engine=DataSourceEngine(source.engine),
        status=DataSourceStatus(source.status),
        message="Connectivity and read-only verification land with the P2 database gateway.",
    )


@router.get("/projects/{project_id}/policy", response_model=PolicyOut)
async def get_policy(
    project_id: uuid.UUID,
    ctx: Annotated[AuthContext, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_session)],
) -> Policy:
    await RegistryService(db).get_project(project_id)  # 404 when the project does not exist
    policy = await db.scalar(select(Policy).where(Policy.project_id == project_id))
    if policy is None:
        raise HTTPException(status_code=404, detail="No policy configured for this project")
    return policy


@router.put("/projects/{project_id}/policy", response_model=PolicyOut)
async def put_policy(
    project_id: uuid.UUID,
    payload: PolicyPut,
    ctx: Annotated[AuthContext, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_session)],
) -> Policy:
    start = time.perf_counter()
    project = await RegistryService(db).get_project(project_id)
    policy = await db.scalar(select(Policy).where(Policy.project_id == project_id))
    if policy is None:
        policy = Policy(project_id=project.id, scope=payload.scope.model_dump())
        db.add(policy)
    else:
        policy.scope = payload.scope.model_dump()
    await db.flush()
    await record_audit_event(
        db,
        user_id=ctx.user_id,
        event_type=AuditEventType.POLICY_UPDATED,
        status="success",
        project_id=project.id,
        detail={"source": "admin_api"},
        latency_ms=_elapsed_ms(start),
    )
    await db.commit()
    return policy
