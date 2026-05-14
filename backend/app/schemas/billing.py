"""
Pydantic schemas for billing (Stripe) requests/responses.
"""
from typing import Optional

from pydantic import BaseModel


class CheckoutSessionRequest(BaseModel):
    plan: str  # "pro" | "enterprise"
    success_url: Optional[str] = None
    cancel_url: Optional[str] = None


class CheckoutSessionResponse(BaseModel):
    checkout_url: str
    session_id: str


class PortalSessionResponse(BaseModel):
    portal_url: str


class SubscriptionResponse(BaseModel):
    model_config = {"from_attributes": True}

    plan: str
    status: str
    stripe_subscription_id: Optional[str]
    current_period_end: Optional[str]
    cancel_at_period_end: bool


class UsageSummaryResponse(BaseModel):
    plan: str
    analyses_used: int
    analyses_limit: int
    storage_used_bytes: int
    storage_limit_bytes: int
    analyses_remaining: int
    usage_percent: float
