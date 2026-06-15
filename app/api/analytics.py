from datetime import date, datetime

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_db

router = APIRouter(prefix="/v1/analytics", tags=["analytics"])


@router.get("/daily-actions")
def daily_actions(
    db: Session = Depends(get_db),
    start: date | None = None,
    end: date | None = None,
):
    # Default: last 30 days if not provided
    params = {}
    where = []
    if start:
        where.append("day >= :start")
        params["start"] = datetime.combine(start, datetime.min.time())
    if end:
        where.append("day <= :end")
        params["end"] = datetime.combine(end, datetime.min.time())

    where_sql = ("WHERE " + " AND ".join(where)) if where else ""
    rows = (
        db.execute(
            text(
                f"""
            SELECT day::date as day, action, event_count
            FROM audit_event_daily_counts
            {where_sql}
            ORDER BY day DESC, action ASC
            LIMIT 500;
            """
            ),
            params,
        )
        .mappings()
        .all()
    )

    return {"items": list(rows)}
