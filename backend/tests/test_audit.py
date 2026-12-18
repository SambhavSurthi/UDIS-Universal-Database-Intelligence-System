"""Audit trail tests (FR-17)."""

from __future__ import annotations

from httpx import AsyncClient
from sqlalchemy import select

from app.audit.models import AuditEvent, AuditEventType
from app.db.session import session_factory
from tests.conftest import create_project_via_api, make_token


async def _all_events() -> list[AuditEvent]:
    async with session_factory()() as db:
        return list((await db.scalars(select(AuditEvent).order_by(AuditEvent.id))).all())


async def test_admin_actions_are_audited(client: AsyncClient) -> None:
    project_id = await create_project_via_api(client, name="audit-co")
    events = await _all_events()
    created = [e for e in events if e.event_type == AuditEventType.PROJECT_CREATED]
    assert len(created) == 1
    assert created[0].project_id == project_id
    assert created[0].user_id == "dev-admin"
    assert created[0].status == "success"


async def test_auth_failures_are_audited(client: AsyncClient) -> None:
    await client.get("/v1/admin/projects", headers={"Authorization": "Bearer bogus"})
    events = await _all_events()
    failures = [e for e in events if e.event_type == AuditEventType.AUTH_FAILURE]
    assert len(failures) == 1
    assert failures[0].status == "denied"
    assert failures[0].project_id is None
    assert failures[0].detail["reason"] == "token verification failed"


async def test_chat_requests_are_audited(client: AsyncClient) -> None:
    project_id = await create_project_via_api(client)
    token = make_token(user_id="alice", project_id=project_id)
    await client.post(
        f"/v1/projects/{project_id}/chat",
        json={"session_id": "sess-1", "message": "hello"},
        headers={"Authorization": f"Bearer {token}"},
    )
    events = await _all_events()
    chats = [e for e in events if e.event_type == AuditEventType.CHAT_REQUEST]
    assert len(chats) == 1
    assert chats[0].project_id == project_id
    assert chats[0].status == "not_implemented"
