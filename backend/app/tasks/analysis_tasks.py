"""
Celery tasks for resume analysis.
Runs in background worker — fetches DB record, calls AI service, updates results.
"""
import asyncio
import uuid
from datetime import datetime, timezone

import structlog
from celery import shared_task

from app.tasks.celery_app import celery_app

logger = structlog.get_logger(__name__)


@celery_app.task(
    bind=True,
    max_retries=3,
    default_retry_delay=30,
    name="app.tasks.analysis_tasks.run_resume_analysis",
)
def run_resume_analysis(self, analysis_id: str):
    """
    Main analysis task.
    Fetches the ResumeAnalysis record, runs AI analysis, saves results.
    """
    logger.info("task_started", task_id=self.request.id, analysis_id=analysis_id)

    async def _run():
        from app.db.session import AsyncSessionLocal
        from app.models.resume import ResumeAnalysis, AnalysisStatus
        from app.services.ai_service import analyze_resume
        from sqlalchemy.future import select

        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(ResumeAnalysis).where(ResumeAnalysis.id == uuid.UUID(analysis_id))
            )
            analysis = result.scalar_one_or_none()
            if not analysis:
                logger.error("analysis_not_found", analysis_id=analysis_id)
                return

            analysis.status = AnalysisStatus.processing
            await db.commit()

            try:
                ai_result = await analyze_resume(
                    resume_text=analysis.resume_text or "",
                    job_description=analysis.job_description or "",
                    job_title=analysis.job_title or "",
                    company_name=analysis.company_name or "",
                )

                analysis.match_score = ai_result.get("match_score")
                analysis.missing_skills = ai_result.get("missing_skills", [])
                analysis.keyword_gaps = ai_result.get("keyword_gaps", [])
                analysis.suggestions = ai_result.get("suggestions", [])
                analysis.rewritten_bullets = ai_result.get("rewritten_bullets", [])
                analysis.summary = ai_result.get("summary", "")
                analysis.status = AnalysisStatus.completed
                analysis.completed_at = datetime.now(timezone.utc)

                logger.info("analysis_completed", analysis_id=analysis_id,
                            score=analysis.match_score)

            except Exception as exc:
                analysis.status = AnalysisStatus.failed
                analysis.error_message = str(exc)[:500]
                logger.error("analysis_failed", analysis_id=analysis_id, error=str(exc))

            await db.commit()

    asyncio.run(_run())
