import io
from datetime import datetime

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_db

router = APIRouter(prefix="/v1/exports", tags=["exports"])


@router.get("/events")
def export_events(
    db: Session = Depends(get_db),
    format: str = Query("parquet", pattern="^(parquet|csv)$"),
    limit: int = Query(5000, ge=1, le=50000),
):
    rows = (
        db.execute(
            text(
                """
            SELECT
              id::text,
              idempotency_key,
              actor_id,
              action,
              entity_type,
              entity_id,
              payload::text as payload_text,
              created_at,
              source_ip,
              user_agent
            FROM audit_events
            ORDER BY created_at DESC
            LIMIT :limit;
            """
            ),
            {"limit": limit},
        )
        .mappings()
        .all()
    )

    df = pd.DataFrame(list(rows))

    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    if format == "csv":
        buf = io.StringIO()
        df.to_csv(buf, index=False)
        buf.seek(0)
        headers = {"Content-Disposition": f'attachment; filename="audit_events_{timestamp}.csv"'}
        return StreamingResponse(iter([buf.getvalue()]), media_type="text/csv", headers=headers)

    # parquet
    table = pa.Table.from_pandas(df)
    out = io.BytesIO()
    pq.write_table(table, out)
    out.seek(0)
    headers = {"Content-Disposition": f'attachment; filename="audit_events_{timestamp}.parquet"'}
    return StreamingResponse(out, media_type="application/octet-stream", headers=headers)
