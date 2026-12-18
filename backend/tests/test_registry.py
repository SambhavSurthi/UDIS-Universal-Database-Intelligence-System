"""Registry flow tests: projects, data sources, and policy (FR-01/FR-02)."""

from __future__ import annotations

from httpx import AsyncClient

from tests.conftest import admin_headers, create_project_via_api


async def test_create_list_and_get_project(client: AsyncClient) -> None:
    response = await client.post(
        "/v1/admin/projects", json={"name": "acme-crm"}, headers=admin_headers()
    )
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "acme-crm"
    assert body["status"] == "active"
    assert body["configuration_version"] == 1

    listed = await client.get("/v1/admin/projects", headers=admin_headers())
    assert listed.status_code == 200
    assert [p["name"] for p in listed.json()] == ["acme-crm"]

    fetched = await client.get(f"/v1/admin/projects/{body['id']}", headers=admin_headers())
    assert fetched.status_code == 200
    assert fetched.json()["name"] == "acme-crm"


async def test_duplicate_project_name_rejected(client: AsyncClient) -> None:
    await create_project_via_api(client, name="acme-crm")
    response = await client.post(
        "/v1/admin/projects", json={"name": "acme-crm"}, headers=admin_headers()
    )
    assert response.status_code == 409


async def test_update_project_bumps_configuration_version(client: AsyncClient) -> None:
    project_id = await create_project_via_api(client)
    response = await client.patch(
        f"/v1/admin/projects/{project_id}",
        json={"status": "disabled"},
        headers=admin_headers(),
    )
    assert response.status_code == 200
    assert response.json()["status"] == "disabled"
    assert response.json()["configuration_version"] == 2


async def test_register_list_activate_disable_source(client: AsyncClient) -> None:
    project_id = await create_project_via_api(client)
    response = await client.post(
        f"/v1/admin/projects/{project_id}/sources",
        json={
            "engine": "postgresql",
            "endpoint_ref": "db.internal:5432/crm",
            "database_name": "crm",
            "capabilities": {"version": "16"},
            "secret_ref": "env://CRM_DB_DSN",
        },
        headers=admin_headers(),
    )
    assert response.status_code == 201
    source = response.json()
    assert source["status"] == "registered"
    assert source["secret_ref"] == "env://CRM_DB_DSN"
    source_id = source["id"]

    listed = await client.get(f"/v1/admin/projects/{project_id}/sources", headers=admin_headers())
    assert listed.status_code == 200
    assert len(listed.json()) == 1

    activated = await client.post(
        f"/v1/admin/sources/{source_id}/activate", headers=admin_headers()
    )
    assert activated.status_code == 200
    assert activated.json()["status"] == "active"

    status = await client.get(f"/v1/admin/sources/{source_id}/status", headers=admin_headers())
    assert status.status_code == 200
    assert status.json()["status"] == "active"

    disabled = await client.post(f"/v1/admin/sources/{source_id}/disable", headers=admin_headers())
    assert disabled.status_code == 200
    assert disabled.json()["status"] == "disabled"


async def test_register_source_on_unknown_project_404(client: AsyncClient) -> None:
    from uuid import uuid4

    response = await client.post(
        f"/v1/admin/projects/{uuid4()}/sources",
        json={"engine": "sqlite", "endpoint_ref": "file.db", "secret_ref": "env://X"},
        headers=admin_headers(),
    )
    assert response.status_code == 404


async def test_register_source_on_disabled_project_rejected(client: AsyncClient) -> None:
    project_id = await create_project_via_api(client)
    await client.patch(
        f"/v1/admin/projects/{project_id}", json={"status": "disabled"}, headers=admin_headers()
    )
    response = await client.post(
        f"/v1/admin/projects/{project_id}/sources",
        json={"engine": "sqlite", "endpoint_ref": "file.db", "secret_ref": "env://X"},
        headers=admin_headers(),
    )
    assert response.status_code == 409


async def test_policy_roundtrip(client: AsyncClient) -> None:
    project_id = await create_project_via_api(client)
    missing = await client.get(f"/v1/admin/projects/{project_id}/policy", headers=admin_headers())
    assert missing.status_code == 404

    response = await client.put(
        f"/v1/admin/projects/{project_id}/policy",
        json={"scope": {"allowed_objects": ["customers"], "row_limit": 250}},
        headers=admin_headers(),
    )
    assert response.status_code == 200
    scope = response.json()["scope"]
    assert scope["allowed_objects"] == ["customers"]
    assert scope["row_limit"] == 250
    assert scope["max_execution_ms"] == 10_000

    fetched = await client.get(f"/v1/admin/projects/{project_id}/policy", headers=admin_headers())
    assert fetched.status_code == 200
    assert fetched.json()["scope"]["row_limit"] == 250
