from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy import desc
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.core.metrics import metrics
from app.api.pagination import Page
from app.api.schemas import (
    AuditEventIn,
    AuditEventOut,
    AuditEventRead,
)
from app.db.models import AuditEvent, OutboxEvent
from app.db.session import get_db

router = APIRouter(prefix="/v1/events", tags=["events"])


@router.post("", response_model=AuditEventOut, status_code=201)
def ingest_event(
    payload: AuditEventIn,
    request: Request,
    db: Session = Depends(get_db),
    idempotency_key: str = Header(..., alias="Idempotency-Key"),
):
    """
    Ingest an audit event in an idempotent way.

    Outbox pattern:
    - We write the AuditEvent + OutboxEvent in the same DB transaction.
    - A background worker later processes OutboxEvent rows.
    """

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

    # IMPORTANT:
    # event.id exists immediately because the model uses default=uuid.uuid4 on the Python side.
    outbox = OutboxEvent(
        topic="audit_event.created",
        event_id=event.id,
        payload={
            "id": str(event.id),
            "actor_id": payload.actor_id,
            "action": payload.action,
            "entity_type": payload.entity_type,
            "entity_id": payload.entity_id,
        },
    )

    db.add(event)
    db.add(outbox)
    metrics.inc_events(1)
    metrics.inc_outbox(1)

    try:
        db.commit()
    except IntegrityError:
        # Most likely: idempotency_key already exists (unique constraint)
        db.rollback()

        existing = (
            db.query(AuditEvent).filter(AuditEvent.idempotency_key == idempotency_key).one_or_none()
        )
        if not existing:
            raise HTTPException(status_code=409, detail="Idempotency conflict")

        # NOTE:
        # We do NOT create a new outbox row here.
        # The original request already created one.
        return AuditEventOut(id=str(existing.id), idempotency_key=existing.idempotency_key)

    db.refresh(event)
    return AuditEventOut(id=str(event.id), idempotency_key=event.idempotency_key)


@router.get("", response_model=Page)
def list_events(
    db: Session = Depends(get_db),
    actor_id: str | None = None,
    action: str | None = None,
    entity_type: str | None = None,
    entity_id: str | None = None,
    limit: int = 50,
    offset: int = 0,
):
    q = db.query(AuditEvent)

    if actor_id:
        q = q.filter(AuditEvent.actor_id == actor_id)
    if action:
        q = q.filter(AuditEvent.action == action)
    if entity_type:
        q = q.filter(AuditEvent.entity_type == entity_type)
    if entity_id:
        q = q.filter(AuditEvent.entity_id == entity_id)

    total = q.count()
    rows = q.order_by(desc(AuditEvent.created_at)).limit(limit).offset(offset).all()

    items = [
        AuditEventRead(
            id=str(r.id),
            idempotency_key=r.idempotency_key,
            actor_id=r.actor_id,
            action=r.action,
            entity_type=r.entity_type,
            entity_id=r.entity_id,
            payload=r.payload,
            created_at=r.created_at,
            source_ip=r.source_ip,
            user_agent=r.user_agent,
        )
        for r in rows
    ]

    return Page(items=items, limit=limit, offset=offset, total=total)

@router.get("/search", response_model=Page)
def search_events(
    q: str,
    db: Session = Depends(get_db),
    limit: int = 50,
    offset: int = 0,
):
    # websearch_to_tsquery supports plain search strings better than to_tsquery
    count_row = db.execute(
        text(
            """
            SELECT count(*)::int AS total
            FROM audit_events
            WHERE to_tsvector(
              'english',
              coalesce(actor_id,'') || ' ' ||
              coalesce(action,'') || ' ' ||
              coalesce(entity_type,'') || ' ' ||
              coalesce(entity_id,'') || ' ' ||
              coalesce(payload::text,'')
            ) @@ websearch_to_tsquery('english', :q);
            """
        ),
        {"q": q},
    ).mappings().one()

    rows = db.execute(
        text(
            """
            SELECT
              id::text,
              idempotency_key,
              actor_id,
              action,
              entity_type,
              entity_id,
              payload,
              created_at,
              source_ip,
              user_agent
            FROM audit_events
            WHERE to_tsvector(
              'english',
              coalesce(actor_id,'') || ' ' ||
              coalesce(action,'') || ' ' ||
              coalesce(entity_type,'') || ' ' ||
              coalesce(entity_id,'') || ' ' ||
              coalesce(payload::text,'')
            ) @@ websearch_to_tsquery('english', :q)
            ORDER BY created_at DESC
            LIMIT :limit OFFSET :offset;
            """
        ),
        {"q": q, "limit": limit, "offset": offset},
    ).mappings().all()

    items = [
        AuditEventRead(
            id=r["id"],
            idempotency_key=r["idempotency_key"],
            actor_id=r["actor_id"],
            action=r["action"],
            entity_type=r["entity_type"],
            entity_id=r["entity_id"],
            payload=r["payload"],
            created_at=r["created_at"],
            source_ip=r["source_ip"],
            user_agent=r["user_agent"],
        )
        for r in rows
    ]

    return Page(items=items, limit=limit, offset=offset, total=count_row["total"])


@router.get("/{event_id}", response_model=AuditEventRead)
def get_event(event_id: str, db: Session = Depends(get_db)):
    row = db.query(AuditEvent).filter(AuditEvent.id == event_id).one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="Event not found")

    return AuditEventRead(
        id=str(row.id),
        idempotency_key=row.idempotency_key,
        actor_id=row.actor_id,
        action=row.action,
        entity_type=row.entity_type,
        entity_id=row.entity_id,
        payload=row.payload,
        created_at=row.created_at,
        source_ip=row.source_ip,
        user_agent=row.user_agent,
    )
