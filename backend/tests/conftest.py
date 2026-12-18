"""Shared test fixtures: in-memory-style SQLite metadata store + auth helpers.

The unit suite runs against SQLite (aiosqlite) so `pytest -q` needs no Docker;
PostgreSQL integration lands with the P2 Testcontainers suite.
"""

from __future__ import annotations

import uuid
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from pathlib import Path

import jwt
import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from app.config import Settings
from app.db.base import Base
from app.db.session import configure_db, dispose_db, get_engine
from app.main import create_app

TEST_JWT_SECRET = "test-secret-key-that-is-longer-than-32-bytes"
TEST_JWT_ISSUER = "test-issuer"
TEST_JWT_AUDIENCE = "test-audience"
DEV_ADMIN_KEY = "dev-admin-key"
DEV_USER_KEY = "dev-user-key"


def build_settings(*, db_url: str, env: str = "test", dev_keys: bool = True) -> Settings:
    keys_json = (
        '{"dev-admin-key": {"user_id": "dev-admin", "roles": ["admin"]},'
        ' "dev-user-key": {"user_id": "dev-user", "roles": []}}'
    )
    return Settings(
        env=env,
        log_level="warning",
        db_url=db_url,
        auth_jwt_algorithm="HS256",
        auth_jwt_secret=TEST_JWT_SECRET,
        auth_jwt_issuer=TEST_JWT_ISSUER,
        auth_jwt_audience=TEST_JWT_AUDIENCE,
        dev_api_keys_json=keys_json if dev_keys else "{}",
    )


def make_token(
    *,
    user_id: str = "alice",
    project_id: uuid.UUID | None = None,
    roles: list[str] | None = None,
    issuer: str | None = None,
    audience: str | None = None,
    secret: str = TEST_JWT_SECRET,
    expires_delta: timedelta = timedelta(hours=1),
) -> str:
    payload: dict[str, object] = {
        "sub": user_id,
        "iss": issuer if issuer is not None else TEST_JWT_ISSUER,
        "aud": audience if audience is not None else TEST_JWT_AUDIENCE,
        "exp": datetime.now(UTC) + expires_delta,
    }
    if roles is not None:
        payload["roles"] = roles
    if project_id is not None:
        payload["project_id"] = str(project_id)
    return jwt.encode(payload, secret, algorithm="HS256")


async def _make_app(tmp_path: Path, *, env: str = "test", dev_keys: bool = True) -> FastAPI:
    settings = build_settings(
        db_url=f"sqlite+aiosqlite:///{tmp_path / 'udis-test.db'}", env=env, dev_keys=dev_keys
    )
    application = create_app(settings)
    configure_db(settings.db_url)
    async with get_engine().begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    return application


@pytest.fixture
async def app(tmp_path: Path) -> AsyncIterator[FastAPI]:
    application = await _make_app(tmp_path)
    yield application
    await dispose_db()


@pytest.fixture
async def production_app(tmp_path: Path) -> AsyncIterator[FastAPI]:
    application = await _make_app(tmp_path, env="production")
    yield application
    await dispose_db()


@pytest.fixture
async def client(app: FastAPI) -> AsyncIterator[AsyncClient]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as test_client:
        yield test_client


def admin_headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {DEV_ADMIN_KEY}"}


def user_headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {DEV_USER_KEY}"}


async def create_project_via_api(client: AsyncClient, *, name: str = "acme-crm") -> uuid.UUID:
    response = await client.post("/v1/admin/projects", json={"name": name}, headers=admin_headers())
    assert response.status_code == 201, response.text
    return uuid.UUID(response.json()["id"])
