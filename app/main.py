from fastapi import FastAPI
from sqlalchemy import text

from app.api.events import router as events_router
from app.core.config import settings
from app.core.logging import setup_logging
from app.core.middleware import RequestIdMiddleware
from app.db.session import engine


def create_app() -> FastAPI:
    setup_logging()

    app = FastAPI(title="AuditFlow", version="0.1.0")
    app.add_middleware(RequestIdMiddleware)

    app.include_router(events_router)

    @app.get("/health")
    def health():
        return {"status": "ok", "env": settings.app_env}

    @app.get("/health/db")
    def health_db():
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ok"}

    return app


app = create_app()
