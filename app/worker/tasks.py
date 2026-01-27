from datetime import datetime

from celery import shared_task
from sqlalchemy.orm import Session

from sqlalchemy import text

from app.db.session import SessionLocal
from app.db.models import OutboxEvent


@shared_task(bind=True, max_retries=3, default_retry_delay=5)
def process_outbox(self):
    db: Session = SessionLocal()
    try:
        # claim a small batch
        rows = (
            db.query(OutboxEvent)
            .filter(OutboxEvent.processed.is_(False))
            .order_by(OutboxEvent.created_at.asc())
            .limit(50)
            .all()
        )

        for row in rows:
            try:
                # pretend we publish to a stream or do downstream work
                # for now: mark processed
                row.processed = True
                row.processed_at = datetime.utcnow()
            except Exception:
                row.attempts += 1
                db.commit()
                raise

        db.commit()
        return {"processed": len(rows)}
    finally:
        db.close()
        
@shared_task
def refresh_materialized_views():
    db: Session = SessionLocal()
    try:
        db.execute(text("REFRESH MATERIALIZED VIEW CONCURRENTLY audit_event_daily_counts;"))
        db.commit()
        return {"refreshed": ["audit_event_daily_counts"]}
    finally:
        db.close()

