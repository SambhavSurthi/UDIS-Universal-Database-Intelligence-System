"""Registry service: project and data-source lifecycle operations."""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.registry.errors import (
    DuplicateProjectNameError,
    ProjectDisabledError,
    ProjectNotFoundError,
    SourceNotFoundError,
)
from app.registry.models import DataSource, DataSourceStatus, Project, ProjectStatus
from app.registry.schemas import DataSourceCreate, ProjectCreate, ProjectUpdate


class RegistryService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def create_project(self, payload: ProjectCreate) -> Project:
        existing = await self._db.scalar(select(Project).where(Project.name == payload.name))
        if existing is not None:
            raise DuplicateProjectNameError(payload.name)
        project = Project(name=payload.name)
        self._db.add(project)
        await self._db.flush()
        return project

    async def list_projects(self) -> list[Project]:
        return list((await self._db.scalars(select(Project).order_by(Project.name))).all())

    async def get_project(self, project_id: uuid.UUID) -> Project:
        project = await self._db.get(Project, project_id)
        if project is None:
            raise ProjectNotFoundError(project_id)
        return project

    async def update_project(self, project_id: uuid.UUID, payload: ProjectUpdate) -> Project:
        project = await self.get_project(project_id)
        if payload.name is not None and payload.name != project.name:
            existing = await self._db.scalar(select(Project).where(Project.name == payload.name))
            if existing is not None:
                raise DuplicateProjectNameError(payload.name)
            project.name = payload.name
        if payload.status is not None:
            project.status = payload.status
        project.configuration_version += 1
        await self._db.flush()
        return project

    async def register_source(self, project_id: uuid.UUID, payload: DataSourceCreate) -> DataSource:
        project = await self.get_project(project_id)
        if project.status != ProjectStatus.ACTIVE:
            raise ProjectDisabledError(project.name)
        source = DataSource(
            project_id=project_id,
            engine=payload.engine,
            endpoint_ref=payload.endpoint_ref,
            database_name=payload.database_name,
            capabilities=payload.capabilities,
            secret_ref=payload.secret_ref,
        )
        self._db.add(source)
        await self._db.flush()
        return source

    async def list_sources(self, project_id: uuid.UUID) -> list[DataSource]:
        await self.get_project(project_id)
        return list(
            (
                await self._db.scalars(
                    select(DataSource).where(DataSource.project_id == project_id)
                )
            ).all()
        )

    async def get_source(self, source_id: uuid.UUID) -> DataSource:
        source = await self._db.get(DataSource, source_id)
        if source is None:
            raise SourceNotFoundError(source_id)
        return source

    async def activate_source(self, source_id: uuid.UUID) -> DataSource:
        source = await self.get_source(source_id)
        # P2 (database gateway) plugs the connectivity + read-only verification here
        # before the status flip (FR-03).
        source.status = DataSourceStatus.ACTIVE
        await self._db.flush()
        return source

    async def disable_source(self, source_id: uuid.UUID) -> DataSource:
        source = await self.get_source(source_id)
        source.status = DataSourceStatus.DISABLED
        await self._db.flush()
        return source
