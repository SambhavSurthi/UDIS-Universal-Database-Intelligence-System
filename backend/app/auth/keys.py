"""Dev-mode API keys.

Keys are configured via UDIS_DEV_API_KEYS_JSON and only work outside production.
They exist so admins and the chat widget can be exercised without a live IdP;
production deployments must disable them (env=production).
"""

from __future__ import annotations

import json

from app.auth.models import AuthContext, DevApiKey
from app.config import Settings


def _parse_dev_keys(raw: str) -> dict[str, DevApiKey]:
    if not raw.strip():
        return {}
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("UDIS_DEV_API_KEYS_JSON is not valid JSON") from exc
    if not isinstance(data, dict):
        raise ValueError("UDIS_DEV_API_KEYS_JSON must be a JSON object")
    keys: dict[str, DevApiKey] = {}
    for name, value in data.items():
        if not isinstance(value, dict):
            raise ValueError(f"dev API key entry '{name}' must be a JSON object")
        keys[name] = DevApiKey.model_validate(value)
    return keys


class DevKeyAuth:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._keys = _parse_dev_keys(settings.dev_api_keys_json)

    def authenticate(self, token: str) -> AuthContext | None:
        if self._settings.is_production:
            return None
        entry = self._keys.get(token)
        if entry is None:
            return None
        return AuthContext(
            user_id=entry.user_id,
            roles=frozenset(entry.roles),
            project_id=entry.project_id,
        )
