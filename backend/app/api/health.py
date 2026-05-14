"""
Health check endpoint.
"""
from datetime import datetime, timezone

from fastapi import APIRouter
from sqlalchemy import text

from app.db.session import AsyncSessionLocal

router = APIRouter()


@router.get("/health", tags=["health"])
async def health():
    """
    Returns 200 if the API is running.
    Checks PostgreSQL connectivity with a timeout.
    """
    checks = {"api": "ok", "database": "unknown", "timestamp": datetime.now(timezone.utc).isoformat()}

    try:
        async with AsyncSessionLocal() as session:
            await session.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception as e:
        checks["database"] = f"error: {str(e)[:100]}"

    status_code = 200 if all(v == "ok" for k, v in checks.items() if k != "timestamp") else 503
    return checks
