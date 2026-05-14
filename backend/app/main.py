"""
ResumeAI — FastAPI application factory
"""
from contextlib import asynccontextmanager

import sentry_sdk
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration

from app.api import auth, billing, health, resume, users
from app.core.config import settings
from app.core.logging import configure_logging
from app.core.middleware import RateLimitMiddleware, RequestIDMiddleware
from app.db.session import engine
from app.models import Base  # noqa: F401  – ensure all models are imported


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle hooks."""
    configure_logging()

    # Initialise Sentry (no-op if DSN is not set)
    if settings.SENTRY_DSN:
        sentry_sdk.init(
            dsn=settings.SENTRY_DSN,
            integrations=[FastApiIntegration(), SqlalchemyIntegration()],
            traces_sample_rate=0.2,
            environment=settings.APP_ENV,
            release=settings.APP_NAME,
        )

    yield

    # Graceful shutdown — close DB engine pool
    await engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(
        title="ResumeAI API",
        description="AI-powered resume review and gap analysis SaaS",
        version="1.0.0",
        docs_url="/docs" if settings.APP_ENV != "production" else None,
        redoc_url="/redoc" if settings.APP_ENV != "production" else None,
        lifespan=lifespan,
    )

    # ── Middleware ─────────────────────────────────────────
    app.add_middleware(RequestIDMiddleware)
    app.add_middleware(RateLimitMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Routers ────────────────────────────────────────────
    app.include_router(health.router, tags=["health"])
    app.include_router(auth.router,    prefix="/api/v1/auth",    tags=["auth"])
    app.include_router(users.router,   prefix="/api/v1/users",   tags=["users"])
    app.include_router(resume.router,  prefix="/api/v1/resumes", tags=["resumes"])
    app.include_router(billing.router, prefix="/api/v1/billing", tags=["billing"])

    return app


app = create_app()
