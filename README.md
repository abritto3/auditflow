# AuditFlow

AuditFlow is an event-driven audit logging + analytics service (FastAPI + Postgres + Redis) using the **Outbox pattern** and a **Celery worker** for async processing.

It supports:
- Idempotent audit event ingestion
- Search (Postgres full-text search)
- Analytics (materialized view + refresh task)
- Alerts (YAML rules evaluated during outbox processing)
- Export to CSV / Parquet (data engineering workflow)
- Basic observability: request IDs, structured logs, metrics
- Redis rate limiting

## Architecture (high level)
API writes:
1) `audit_events` (source of truth)
2) `outbox_events` (async work queue) in the same DB transaction

Worker processes `outbox_events` and may generate `alerts`.

## Quick start (Windows / PowerShell)
```powershell
# 1) start infra
docker compose up -d

# 2) run migrations
python -m alembic upgrade head

# 3) start API
uvicorn app.main:app --reload

# 4) seed demo data
python -m scripts.seed_events
