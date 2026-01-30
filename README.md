# AuditFlow

AuditFlow is an **event-driven audit logging and analytics service** built with FastAPI, Postgres, Redis, and Celery.

It demonstrates how to design **reliable backend systems** using:
- idempotent APIs
- the outbox pattern
- async background processing
- analytics-friendly data models

This project is designed as a **portfolio-quality backend/data engineering system**, not a toy CRUD app.

---

## Why this project exists

Many production systems need:
- immutable audit logs (who did what, when, and where)
- reliable async processing (alerts, analytics, exports)
- searchable event history
- data that can be consumed by analytics tools

AuditFlow models how a real SaaS backend might solve these problems.

---

## High-level architecture

**Write path**

Client
→ FastAPI API
→ audit_events (Postgres)
→ outbox_events (Postgres, same transaction)


**Async processing**

Celery worker
→ processes outbox_events
→ evaluates rules
→ creates alerts
→ refreshes analytics views


**Read / analytics**
- REST APIs for querying and searching events
- Postgres full-text search
- Materialized views for daily aggregates
- CSV / Parquet exports for downstream analytics

---

## Key features

### Core backend
- Idempotent event ingestion (`Idempotency-Key` header)
- PostgreSQL as source of truth
- SQLAlchemy + Alembic migrations
- Dockerized local development

### Reliability patterns
- Outbox pattern for async processing
- Background workers with retries
- Exactly-once–style behavior for event ingestion

### Observability
- Request ID middleware
- Structured logs
- `/metrics` endpoint (Prometheus-style counters)

### Analytics & data engineering
- Materialized views for daily aggregates
- Full-text search (Postgres FTS)
- Export events to CSV or Parquet
- Rule-based alert generation (YAML policies)

---

## Tech stack

- **API:** FastAPI
- **Database:** PostgreSQL
- **Async / queue:** Celery + Redis
- **ORM / migrations:** SQLAlchemy, Alembic
- **Analytics:** Postgres materialized views
- **Data export:** Pandas, PyArrow
- **CI:** GitHub Actions

---

### Trade-offs and future work

- Postgres used instead of Kafka for simplicity

- Redis-based rate limiting could be extended to user/API-key level

- Rule engine could support more complex conditions

- OpenSearch could replace Postgres FTS at scale

---

## Running locally (Windows / PowerShell)

```powershell
# start infra
docker compose up -d

# run migrations
python -m alembic upgrade head

# start API
uvicorn app.main:app --reload

# seed demo data
python -m scripts.seed_events

Start worker (second terminal)
python -m celery -A app.worker.celery_app.celery_app worker -l info -Q outbox

Example API usage

Ingest an audit event (idempotent)

$headers = @{ "Idempotency-Key"="demo-1"; "Content-Type"="application/json" }
$body = @{
  actor_id="user_1"
  action="change_role"
  entity_type="user"
  entity_id="user_1"
  payload=@{ role="admin" }
} | ConvertTo-Json -Depth 5

Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/v1/events" -Headers $headers -Body $body


Search events

Invoke-RestMethod "http://127.0.0.1:8000/v1/events/search?q=change_role"

Analytics

Invoke-RestMethod "http://127.0.0.1:8000/v1/analytics/daily-actions"

Alerts

Invoke-RestMethod "http://127.0.0.1:8000/v1/alerts"

Export

/v1/exports/events?format=csv

/v1/exports/events?format=parquet


