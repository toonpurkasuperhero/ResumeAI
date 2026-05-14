"""
Pydantic schemas for resume analysis requests/responses.
"""
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ResumeUploadRequest(BaseModel):
    job_description: str = Field(min_length=50, max_length=10000)
    job_title: Optional[str] = Field(None, max_length=255)
    company_name: Optional[str] = Field(None, max_length=255)


class ResumeAnalysisResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    user_id: uuid.UUID
    file_name: str
    status: str
    match_score: Optional[float]
    missing_skills: Optional[List[str]]
    keyword_gaps: Optional[List[str]]
    suggestions: Optional[List[Dict[str, Any]]]
    rewritten_bullets: Optional[List[Dict[str, str]]]
    summary: Optional[str]
    task_id: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]


class AnalysisListResponse(BaseModel):
    items: List[ResumeAnalysisResponse]
    total: int
    page: int
    per_page: int


class S3PresignedUrlResponse(BaseModel):
    upload_url: str
    s3_key: str
    expires_in: int = 3600
