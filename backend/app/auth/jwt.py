"""JWT verification for signed-token passthrough.

Validates signature, issuer, audience, and expiry, then extracts the verified
principal. HS256 (shared secret) is the dev default; RS256 with a public key is
supported for production IdPs.
"""

from __future__ import annotations

import uuid

import jwt

from app.auth.models import AuthContext
from app.config import Settings


class InvalidToken(Exception):
    """Raised when a bearer token fails verification or carries malformed claims."""


class JwtVerifier:
    def __init__(self, settings: Settings) -> None:
        self._algorithm = settings.auth_jwt_algorithm
        self._issuer = settings.auth_jwt_issuer
        self._audience = settings.auth_jwt_audience
        self._key = (
            settings.auth_jwt_public_key if self._algorithm == "RS256" else settings.auth_jwt_secret
        )

    def verify(self, token: str) -> AuthContext:
        try:
            payload = jwt.decode(
                token,
                self._key,
                algorithms=[self._algorithm],
                issuer=self._issuer,
                audience=self._audience,
                options={"require": ["exp", "sub", "iss", "aud"]},
            )
        except jwt.PyJWTError as exc:
            raise InvalidToken("signature, issuer, audience, or expiry check failed") from exc

        sub = payload.get("sub")
        if not isinstance(sub, str) or not sub:
            raise InvalidToken("missing or invalid subject claim")

        roles_raw = payload.get("roles", [])
        if not isinstance(roles_raw, list) or not all(isinstance(role, str) for role in roles_raw):
            raise InvalidToken("invalid roles claim")

        project_id: uuid.UUID | None = None
        project_id_raw = payload.get("project_id")
        if project_id_raw is not None:
            if not isinstance(project_id_raw, str):
                raise InvalidToken("invalid project_id claim")
            try:
                project_id = uuid.UUID(project_id_raw)
            except ValueError as exc:
                raise InvalidToken("invalid project_id claim") from exc

        return AuthContext(user_id=sub, roles=frozenset(roles_raw), project_id=project_id)
