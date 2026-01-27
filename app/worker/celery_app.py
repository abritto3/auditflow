from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "auditflow",
    broker=settings.redis_url,
    backend=settings.redis_url,
)

celery_app.conf.task_routes = {
    "app.worker.tasks.process_outbox": {"queue": "outbox"},
}
