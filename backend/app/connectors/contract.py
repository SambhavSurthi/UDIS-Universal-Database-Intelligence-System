"""Reserved in-network connector contract (PRD §6.2, deferred to P8).

The connector is a small outbound-only agent that runs inside the customer's
network for databases that are not directly reachable. These shapes fix the
contract now so the gateway (P2) never hard-codes connection modes later.
"""

from __future__ import annotations

import uuid
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field


class ConnectorMode(StrEnum):
    DIRECT = "direct"
    IN_NETWORK = "in_network"
    API = "api"


class ConnectorRegistration(BaseModel):
    connector_id: str = Field(min_length=1)
    mode: ConnectorMode
    project_id: uuid.UUID
    capabilities: list[str] = Field(default_factory=list)


class ConnectorCommand(BaseModel):
    command_id: str = Field(min_length=1)
    action: Literal["discover", "profile", "execute", "cancel", "health"]
    payload: dict[str, object] = Field(default_factory=dict)


class ConnectorResult(BaseModel):
    command_id: str
    status: Literal["ok", "error", "denied"]
    data: dict[str, object] | None = None
    error: str | None = None
