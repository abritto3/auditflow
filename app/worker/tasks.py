from datetime import datetime

from celery import shared_task
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.rules import RuleEngine
from app.db.models import Alert, OutboxEvent
from app.db.session import SessionLocal


@shared_task(bind=True, max_retries=3, default_retry_delay=5)
def process_outbox(self):
    """
    Process unhandled outbox events.

    For each OutboxEvent:
    - Evaluate YAML rules against row.payload
    - If rules match, create Alert rows
    - Mark OutboxEvent as processed

    This simulates downstream async processing (publishing to a stream, alerting, etc.).
    """
    db: Session = SessionLocal()
    engine = RuleEngine()

    try:
        rows = (
            db.query(OutboxEvent)
            .filter(OutboxEvent.processed.is_(False))
            .order_by(OutboxEvent.created_at.asc())
            .limit(50)
            .all()
        )

        for row in rows:
            try:
                # 1) Evaluate rules based on outbox payload
                # row.payload is expected to be a dict
                matches = engine.evaluate(row.payload or {})

                # 2) Create alerts for each rule match
                for m in matches:
                    db.add(
                        Alert(
                            event_id=row.event_id,
                            rule_id=m.rule_id,
                            severity=m.severity,
                            message=m.message,
                        )
                    )

                # 3) Mark outbox row processed
                row.processed = True
                row.processed_at = datetime.utcnow()

            except Exception as exc:
                # Track attempts and retry (simple approach for now)
                row.attempts += 1
                db.commit()
                raise self.retry(exc=exc) from exc

        db.commit()
        return {"processed": len(rows)}

    finally:
        db.close()


@shared_task
def refresh_materialized_views():
    """
    Refresh analytics materialized views.

    NOTE:
    REFRESH MATERIALIZED VIEW CONCURRENTLY requires a unique index on the MV.
    If you hit issues locally, you can change this to a non-concurrent refresh.
    """
    db: Session = SessionLocal()
    try:
        db.execute(text("REFRESH MATERIALIZED VIEW CONCURRENTLY audit_event_daily_counts;"))
        db.commit()
        return {"refreshed": ["audit_event_daily_counts"]}
    finally:
        db.close()
