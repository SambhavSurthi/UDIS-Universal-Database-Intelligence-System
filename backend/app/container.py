"""Per-application container of singleton services."""

from __future__ import annotations

from dataclasses import dataclass

from app.auth.jwt import JwtVerifier
from app.auth.keys import DevKeyAuth
from app.config import Settings


@dataclass(frozen=True)
class AppContainer:
    settings: Settings
    verifier: JwtVerifier
    dev_keys: DevKeyAuth


def build_container(settings: Settings) -> AppContainer:
    return AppContainer(
        settings=settings,
        verifier=JwtVerifier(settings),
        dev_keys=DevKeyAuth(settings),
    )
