"""Auth tests: JWT passthrough, dev keys, tenant scoping (PRD §11.1)."""

from __future__ import annotations

import uuid
from datetime import timedelta

from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from tests.conftest import DEV_ADMIN_KEY, make_token


async def test_missing_token_rejected(client: AsyncClient) -> None:
    response = await client.get("/v1/admin/projects")
    assert response.status_code == 401


async def test_garbage_token_rejected(client: AsyncClient) -> None:
    response = await client.get("/v1/admin/projects", headers={"Authorization": "Bearer not-a-jwt"})
    assert response.status_code == 401


async def test_wrong_issuer_rejected(client: AsyncClient) -> None:
    token = make_token(issuer="evil-issuer")
    response = await client.get("/v1/admin/projects", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


async def test_expired_token_rejected(client: AsyncClient) -> None:
    token = make_token(expires_delta=timedelta(hours=-1))
    response = await client.get("/v1/admin/projects", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


async def test_admin_jwt_can_access_admin_routes(client: AsyncClient) -> None:
    token = make_token(user_id="admin-alice", roles=["admin"])
    response = await client.get("/v1/admin/projects", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200


async def test_non_admin_jwt_gets_403_on_admin_routes(client: AsyncClient) -> None:
    token = make_token(user_id="plain-bob")
    response = await client.get("/v1/admin/projects", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403


async def test_dev_key_works_outside_production(client: AsyncClient) -> None:
    response = await client.get(
        "/v1/admin/projects", headers={"Authorization": f"Bearer {DEV_ADMIN_KEY}"}
    )
    assert response.status_code == 200


async def test_dev_keys_disabled_in_production(production_app: FastAPI) -> None:
    transport = ASGITransport(app=production_app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get(
            "/v1/admin/projects", headers={"Authorization": f"Bearer {DEV_ADMIN_KEY}"}
        )
        assert response.status_code == 401


async def test_token_project_mismatch_gets_403(client: AsyncClient) -> None:
    token = make_token(project_id=uuid.uuid4())
    response = await client.post(
        f"/v1/projects/{uuid.uuid4()}/chat",
        json={"session_id": "s1", "message": "hello"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403
