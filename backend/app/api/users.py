"""
Users router: profile, settings, referral, usage.
"""
import structlog
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdateRequest

router = APIRouter()
logger = structlog.get_logger(__name__)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """Return the authenticated user's profile."""
    return UserResponse.model_validate(current_user)


@router.patch("/me", response_model=UserResponse)
async def update_me(
    data: UserUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update the authenticated user's profile."""
    if data.full_name is not None:
        current_user.full_name = data.full_name
    if data.avatar_url is not None:
        current_user.avatar_url = data.avatar_url
    await db.commit()
    await db.refresh(current_user)
    logger.info("user_updated", user_id=str(current_user.id))
    return UserResponse.model_validate(current_user)


@router.get("/me/referral")
async def get_referral_info(current_user: User = Depends(get_current_user)):
    """Return the user's referral link and stats."""
    return {
        "referral_code": current_user.referral_code,
        "referral_url": f"https://resumeai.app/signup?ref={current_user.referral_code}",
    }
