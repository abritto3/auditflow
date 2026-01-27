from pydantic import BaseModel, Field


class AuditEventIn(BaseModel):
    actor_id: str = Field(min_length=1, max_length=64)
    action: str = Field(min_length=1, max_length=64)
    entity_type: str = Field(min_length=1, max_length=64)
    entity_id: str = Field(min_length=1, max_length=128)
    payload: dict = Field(default_factory=dict)


class AuditEventOut(BaseModel):
    id: str
    idempotency_key: str
