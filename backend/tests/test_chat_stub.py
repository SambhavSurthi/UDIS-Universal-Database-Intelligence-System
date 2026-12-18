"""Chat contract stub tests (PRD §11.1/§11.2)."""

from __future__ import annotations

import uuid

from httpx import AsyncClient

from tests.conftest import admin_headers, create_project_via_api, make_token


async def test_chat_returns_contract_shape(client: AsyncClient) -> None:
    project_id = await create_project_via_api(client)
    token = make_token(user_id="alice", project_id=project_id)
    response = await client.post(
        f"/v1/projects/{project_id}/chat",
        json={"session_id": "sess-1", "message": "Find customers in Hyderabad"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "not_implemented"
    assert "not been implemented" in body["message"]
    assert body["warnings"] == ["query pipeline not implemented"]


async def test_chat_unknown_project_404(client: AsyncClient) -> None:
    # Admin token bypasses tenant scoping so the 404 comes from the project lookup itself.
    token = make_token(user_id="admin-alice", roles=["admin"])
    response = await client.post(
        f"/v1/projects/{uuid.uuid4()}/chat",
        json={"session_id": "sess-1", "message": "hello"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 404


async def test_chat_disabled_project_403(client: AsyncClient) -> None:
    project_id = await create_project_via_api(client)
    await client.patch(
        f"/v1/admin/projects/{project_id}", json={"status": "disabled"}, headers=admin_headers()
    )
    token = make_token(user_id="alice", project_id=project_id)
    response = await client.post(
        f"/v1/projects/{project_id}/chat",
        json={"session_id": "sess-1", "message": "hello"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403


async def test_admin_can_chat_any_project(client: AsyncClient) -> None:
    project_id = await create_project_via_api(client)
    token = make_token(user_id="admin-alice", roles=["admin"])
    response = await client.post(
        f"/v1/projects/{project_id}/chat",
        json={"session_id": "sess-1", "message": "hello"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
