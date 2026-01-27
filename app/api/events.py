from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.schemas import AuditEventIn, AuditEventOut
from app.db.models import AuditEvent
from app.db.session import get_db

router = APIRouter(prefix="/v1/events", tags=["events"])


@router.post("", response_model=AuditEventOut, status_code=201)
def ingest_event(
    payload: AuditEventIn,
    request: Request,
    db: Session = Depends(get_db),
    idempotency_key: str = Header(..., alias="Idempotency-Key"),
):
    event = AuditEvent(
        idempotency_key=idempotency_key,
        actor_id=payload.actor_id,
        action=payload.action,
        entity_type=payload.entity_type,
        entity_id=payload.entity_id,
        payload=payload.payload,
        source_ip=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )

    db.add(event)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        # already ingested with same idempotency key — return existing
        existing = (
            db.query(AuditEvent).filter(AuditEvent.idempotency_key == idempotency_key).one_or_none()
        )
        if not existing:
            raise HTTPException(status_code=409, detail="Idempotency conflict")
        return AuditEventOut(id=str(existing.id), idempotency_key=existing.idempotency_key)

    db.refresh(event)
    return AuditEventOut(id=str(event.id), idempotency_key=event.idempotency_key)
