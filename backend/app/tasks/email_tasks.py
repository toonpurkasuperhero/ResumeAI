"""
Celery beat tasks: daily upgrade nudge emails, monthly usage reset.
"""
import asyncio
import structlog
from app.tasks.celery_app import celery_app

logger = structlog.get_logger(__name__)


@celery_app.task(name="app.tasks.email_tasks.send_upgrade_nudges")
def send_upgrade_nudges():
    """Daily task: email users who are at 80%+ of their plan limit."""
    async def _run():
        from app.db.session import AsyncSessionLocal
        from app.models.user import User, UserRole
        from app.services.email_service import send_upgrade_nudge_email
        from app.core.config import settings
        from sqlalchemy.future import select

        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(User).where(
                    User.role == UserRole.free,
                    User.is_active == True,
                )
            )
            users = result.scalars().all()
            limit = settings.FREE_ANALYSES_PER_MONTH
            for user in users:
                usage_pct = (user.analyses_used_this_month / limit) * 100
                if usage_pct >= 80:
                    send_upgrade_nudge_email(user.email, round(usage_pct, 1))
                    logger.info("upgrade_nudge_sent", user_id=str(user.id), pct=usage_pct)

    asyncio.run(_run())


@celery_app.task(name="app.tasks.email_tasks.reset_monthly_usage")
def reset_monthly_usage():
    """Monthly task: reset analyses_used_this_month counter for all users."""
    async def _run():
        from app.db.session import AsyncSessionLocal
        from app.models.user import User
        from sqlalchemy import update

        async with AsyncSessionLocal() as db:
            await db.execute(update(User).values(analyses_used_this_month=0))
            await db.commit()
            logger.info("monthly_usage_reset_complete")

    asyncio.run(_run())
