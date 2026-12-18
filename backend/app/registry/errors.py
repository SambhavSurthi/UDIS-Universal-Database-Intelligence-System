"""Registry domain errors, mapped to HTTP status codes in app.main."""

from __future__ import annotations

import uuid


class RegistryError(Exception):
    """Base for registry domain errors."""


class ProjectNotFoundError(RegistryError):
    def __init__(self, project_id: uuid.UUID) -> None:
        super().__init__(f"project {project_id} not found")
        self.project_id = project_id


class SourceNotFoundError(RegistryError):
    def __init__(self, source_id: uuid.UUID) -> None:
        super().__init__(f"data source {source_id} not found")
        self.source_id = source_id


class DuplicateProjectNameError(RegistryError):
    def __init__(self, name: str) -> None:
        super().__init__(f"a project named '{name}' already exists")


class ProjectDisabledError(RegistryError):
    def __init__(self, name: str) -> None:
        super().__init__(f"project '{name}' is disabled")


class InvalidStatusTransitionError(RegistryError):
    def __init__(self, current: str, target: str) -> None:
        super().__init__(f"cannot transition from '{current}' to '{target}'")
