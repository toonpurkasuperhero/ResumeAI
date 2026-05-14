"""
Celery application setup.
"""
from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "resumeai",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["app.tasks.analysis_tasks", "app.tasks.email_tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    task_always_eager=True,
    task_eager_propagates=True,
    worker_prefetch_multiplier=1,
    # Beat schedule for recurring tasks
    beat_schedule={
        "send-upgrade-nudges": {
            "task": "app.tasks.email_tasks.send_upgrade_nudges",
            "schedule": 86400.0,  # daily
        },
        "reset-monthly-usage": {
            "task": "app.tasks.email_tasks.reset_monthly_usage",
            "schedule": 2592000.0,  # monthly (30 days)
        },
    },
)
