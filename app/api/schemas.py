from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class AuditEventRead(BaseModel):
    id: str
    idempotency_key: str
    actor_id: str
    action: str
    entity_type: str
    entity_id: str
    payload: dict[str, Any]
    created_at: datetime
    source_ip: str | None = None
    user_agent: str | None = None


class AuditEventIn(BaseModel):
    actor_id: str = Field(min_length=1, max_length=64)
    action: str = Field(min_length=1, max_length=64)
    entity_type: str = Field(min_length=1, max_length=64)
    entity_id: str = Field(min_length=1, max_length=128)
    payload: dict = Field(default_factory=dict)


class AuditEventOut(BaseModel):
    id: str
    idempotency_key: str
