"""
Resume router: upload, trigger analysis, poll status, list history.
"""
import uuid
from datetime import datetime, timezone

import structlog
from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.api.deps import get_current_user
from app.core.config import settings
from app.db.session import get_db
from app.models.resume import ResumeAnalysis, AnalysisStatus
from app.models.user import User, UserRole
from app.schemas.resume import AnalysisListResponse, ResumeAnalysisResponse, S3PresignedUrlResponse
from app.services.s3_service import generate_presigned_upload_url
from app.tasks.analysis_tasks import run_resume_analysis

router = APIRouter()
logger = structlog.get_logger(__name__)


def _get_plan_limit(user: User) -> int:
    if user.role in (UserRole.enterprise, UserRole.admin):
        return 999999
    if user.role == UserRole.pro:
        return settings.PRO_ANALYSES_PER_MONTH
    return settings.FREE_ANALYSES_PER_MONTH


@router.post("/upload-url", response_model=S3PresignedUrlResponse)
async def get_upload_url(
    file_name: str,
    current_user: User = Depends(get_current_user),
):
    """Generate a presigned S3 URL for direct browser-to-S3 upload."""
    s3_key = f"uploads/{current_user.id}/{uuid.uuid4()}/{file_name}"
    upload_url = generate_presigned_upload_url(s3_key)
    return S3PresignedUrlResponse(upload_url=upload_url, s3_key=s3_key)


@router.post("", response_model=ResumeAnalysisResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_analysis(
    job_description: str = Form(..., min_length=50),
    job_title: str = Form(None),
    company_name: str = Form(None),
    s3_key: str = Form(None),
    file: UploadFile = File(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Start an AI analysis. Returns 202 immediately; poll GET /resumes/{id} for results."""
    limit = _get_plan_limit(current_user)
    if current_user.analyses_used_this_month >= limit:
        raise HTTPException(
            status_code=429,
            detail=f"Monthly analysis limit ({limit}) reached. Upgrade your plan.",
        )

    resume_text = None
    file_name = "resume.txt"
    file_size = 0

    if file:
        content = await file.read()
        file_name = file.filename or "resume"
        file_size = len(content)
        resume_text = content.decode("utf-8", errors="ignore")[:50000]

    analysis = ResumeAnalysis(
        user_id=current_user.id,
        file_name=file_name,
        file_size_bytes=file_size,
        s3_key=s3_key,
        job_description=job_description,
        job_title=job_title,
        company_name=company_name,
        resume_text=resume_text,
        status=AnalysisStatus.pending,
    )
    db.add(analysis)
    current_user.analyses_used_this_month += 1
    await db.commit()
    await db.refresh(analysis)

    task = run_resume_analysis.delay(str(analysis.id))
    analysis.task_id = task.id
    await db.commit()

    logger.info("analysis_queued", analysis_id=str(analysis.id))
    return ResumeAnalysisResponse.model_validate(analysis)


@router.get("/{analysis_id}", response_model=ResumeAnalysisResponse)
async def get_analysis(
    analysis_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ResumeAnalysis).where(
            ResumeAnalysis.id == analysis_id,
            ResumeAnalysis.user_id == current_user.id,
        )
    )
    analysis = result.scalar_one_or_none()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return ResumeAnalysisResponse.model_validate(analysis)


@router.get("", response_model=AnalysisListResponse)
async def list_analyses(
    page: int = 1,
    per_page: int = 20,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    offset = (page - 1) * per_page
    result = await db.execute(
        select(ResumeAnalysis)
        .where(ResumeAnalysis.user_id == current_user.id)
        .order_by(ResumeAnalysis.created_at.desc())
        .offset(offset)
        .limit(per_page)
    )
    analyses = result.scalars().all()
    return AnalysisListResponse(
        items=[ResumeAnalysisResponse.model_validate(a) for a in analyses],
        total=len(analyses),
        page=page,
        per_page=per_page,
    )


@router.delete("/{analysis_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_analysis(
    analysis_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ResumeAnalysis).where(
            ResumeAnalysis.id == analysis_id,
            ResumeAnalysis.user_id == current_user.id,
        )
    )
    analysis = result.scalar_one_or_none()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    await db.delete(analysis)
    await db.commit()
