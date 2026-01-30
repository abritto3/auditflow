from fastapi import FastAPI
from sqlalchemy import text

from app.api.analytics import router as analytics_router
from app.api.events import router as events_router
from app.core.config import settings
from app.core.logging import setup_logging
from app.core.middleware import RequestIdMiddleware
from app.db.session import engine
from fastapi.responses import PlainTextResponse
from app.core.metrics import metrics
from app.api.exports import router as exports_router
from app.api.alerts import router as alerts_router
from app.core.middleware_rate_limit import RateLimitMiddleware






def create_app() -> FastAPI:
    setup_logging()

    app = FastAPI(title="AuditFlow", version="0.1.0")
    app.add_middleware(RequestIdMiddleware)
    app.add_middleware(RateLimitMiddleware)
    
    app.include_router(exports_router)
    app.include_router(alerts_router)
    app.include_router(events_router)
    app.include_router(analytics_router)

    @app.get("/health")
    def health():
        return {"status": "ok", "env": settings.app_env}

    @app.get("/health/db")
    def health_db():
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ok"}
    
    @app.get("/metrics", response_class=PlainTextResponse)
    def prometheus_metrics():
        return metrics.render()

    return app


app = create_app()
