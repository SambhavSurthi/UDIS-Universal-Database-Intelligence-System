"""FastAPI application factory.

The app is a modular monolith (PRD §7): every subsystem is a package behind
adapter interfaces; customer databases are reached only through the gateway (P2).
"""

from __future__ import annotations

import logging
import time
import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response

from app.api import admin, chat, health
from app.config import Settings, get_settings
from app.container import build_container
from app.db.session import configure_db, dispose_db
from app.logging import request_id_var, setup_logging
from app.registry.errors import (
    DuplicateProjectNameError,
    InvalidStatusTransitionError,
    ProjectDisabledError,
    ProjectNotFoundError,
    RegistryError,
    SourceNotFoundError,
)

logger = logging.getLogger(__name__)

_ERROR_STATUS: dict[type[RegistryError], int] = {
    ProjectNotFoundError: 404,
    SourceNotFoundError: 404,
    DuplicateProjectNameError: 409,
    ProjectDisabledError: 409,
    InvalidStatusTransitionError: 400,
}


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Generates/propagates request IDs into logs and the response."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        request_id = request.headers.get("X-Request-Id", uuid.uuid4().hex)
        token = request_id_var.set(request_id)
        start = time.perf_counter()
        try:
            response = await call_next(request)
        finally:
            request_id_var.reset(token)
        response.headers["X-Request-Id"] = request_id
        logger.info(
            "request completed",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "latency_ms": int((time.perf_counter() - start) * 1000),
            },
        )
        return response


def create_app(settings: Settings | None = None) -> FastAPI:
    app_settings = settings or get_settings()
    setup_logging(app_settings.log_level)
    container = build_container(app_settings)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        configure_db(app_settings.db_url)
        yield
        await dispose_db()

    app = FastAPI(title="UDIS API", version="0.1.0", lifespan=lifespan)
    app.state.container = container
    app.add_middleware(RequestContextMiddleware)
    app.include_router(health.router)
    app.include_router(admin.router)
    app.include_router(chat.router)

    @app.exception_handler(RegistryError)
    async def registry_error_handler(_request: Request, exc: RegistryError) -> JSONResponse:
        status_code = _ERROR_STATUS.get(type(exc), 400)
        return JSONResponse(status_code=status_code, content={"detail": str(exc)})

    return app


app = create_app()
