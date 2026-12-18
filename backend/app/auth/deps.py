"""FastAPI auth dependencies: bearer extraction, principal resolution, tenant scoping.

Every authenticated failure is audited (FR-17); tokens and keys are never logged.
"""

from __future__ import annotations

import logging
import uuid
from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.audit.models import AuditEventType, record_audit_event
from app.auth.jwt import InvalidToken
from app.auth.models import AuthContext
from app.container import AppContainer
from app.db.session import get_session

logger = logging.getLogger(__name__)


def extract_bearer(authorization: str | None) -> str | None:
    if not authorization:
        return None
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        return None
    return token


async def _audit_auth_failure(db: AsyncSession, container: AppContainer, reason: str) -> None:
    try:
        await record_audit_event(
            db,
            user_id="-",
            event_type=AuditEventType.AUTH_FAILURE,
            status="denied",
            detail={"reason": reason},
        )
        await db.commit()
    except Exception:
        logger.exception("failed to record auth failure audit event")


async def get_auth_context(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_session)],
    authorization: Annotated[str | None, Header()] = None,
) -> AuthContext:
    container = _container_from(request)
    token = extract_bearer(authorization)
    if token is None:
        await _audit_auth_failure(db, container, "missing bearer token")
        raise HTTPException(status_code=401, detail="Missing bearer token")

    dev_context = container.dev_keys.authenticate(token)
    if dev_context is not None:
        return dev_context

    try:
        return container.verifier.verify(token)
    except InvalidToken:
        await _audit_auth_failure(db, container, "token verification failed")
        raise HTTPException(status_code=401, detail="Invalid bearer token") from None


def require_admin(ctx: Annotated[AuthContext, Depends(get_auth_context)]) -> AuthContext:
    if not ctx.is_admin:
        raise HTTPException(status_code=403, detail="Admin role required")
    return ctx


def project_access(
    project_id: uuid.UUID,
    ctx: Annotated[AuthContext, Depends(get_auth_context)],
) -> AuthContext:
    """Tenant scoping (invariant 4): a non-admin principal may only act on its own project."""
    if not ctx.is_admin and ctx.project_id != project_id:
        raise HTTPException(status_code=403, detail="Not authorized for this project")
    return ctx


def _container_from(request: Request) -> AppContainer:
    from typing import cast

    return cast(AppContainer, request.app.state.container)
