from fastapi import APIRouter, Depends
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.db.models import Alert
from app.db.session import get_db

router = APIRouter(prefix="/v1/alerts", tags=["alerts"])


@router.get("")
def list_alerts(db: Session = Depends(get_db), limit: int = 50, offset: int = 0):
    q = db.query(Alert)
    total = q.count()
    rows = q.order_by(desc(Alert.created_at)).limit(limit).offset(offset).all()
    items = [
        {
            "id": r.id,
            "event_id": str(r.event_id),
            "rule_id": r.rule_id,
            "severity": r.severity,
            "message": r.message,
            "created_at": r.created_at,
        }
        for r in rows
    ]
    return {"items": items, "limit": limit, "offset": offset, "total": total}
