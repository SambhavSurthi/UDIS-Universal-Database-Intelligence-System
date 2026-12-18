"""Structured JSON logging with request-ID propagation (PRD §13 observability).

Standard library only; OpenTelemetry export is a later upgrade (PRD §15).
"""

from __future__ import annotations

import json
import logging
import sys
from contextvars import ContextVar
from datetime import UTC, datetime
from typing import Any

request_id_var: ContextVar[str] = ContextVar("request_id", default="-")

_LOG_CONTEXT_KEYS = (
    "latency_ms",
    "event_type",
    "project_id",
    "user_id",
    "source_id",
    "method",
    "path",
    "status_code",
)


class JsonFormatter(logging.Formatter):
    """One JSON object per log record; context keys are included when present."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": request_id_var.get(),
        }
        if record.exc_info is not None:
            payload["exc_info"] = self.formatException(record.exc_info)
        for key in _LOG_CONTEXT_KEYS:
            value = getattr(record, key, None)
            if value is not None:
                payload[key] = value
        return json.dumps(payload, default=str)


def setup_logging(level: str) -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(level.upper())
