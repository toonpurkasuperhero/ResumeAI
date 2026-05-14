"""
Billing router: Stripe checkout, customer portal, webhooks, usage summary.
"""
import structlog
import stripe
from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.api.deps import get_current_user
from app.core.config import settings
from app.db.session import get_db
from app.models.subscription import Subscription, SubscriptionStatus
from app.models.user import User, UserRole
from app.schemas.billing import (
    CheckoutSessionRequest,
    CheckoutSessionResponse,
    PortalSessionResponse,
    SubscriptionResponse,
    UsageSummaryResponse,
)

router = APIRouter()
logger = structlog.get_logger(__name__)

stripe.api_key = settings.STRIPE_SECRET_KEY

PLAN_PRICE_MAP = {
    "pro": settings.STRIPE_PRO_PRICE_ID,
    "enterprise": settings.STRIPE_ENTERPRISE_PRICE_ID,
}
PLAN_LIMITS = {
    "free": settings.FREE_ANALYSES_PER_MONTH,
    "pro": settings.PRO_ANALYSES_PER_MONTH,
    "enterprise": 999999,
}
STORAGE_LIMITS = {
    "free": settings.FREE_STORAGE_MB * 1024 * 1024,
    "pro": settings.PRO_STORAGE_MB * 1024 * 1024,
    "enterprise": settings.ENTERPRISE_STORAGE_MB * 1024 * 1024,
}


@router.post("/checkout", response_model=CheckoutSessionResponse)
async def create_checkout_session(
    data: CheckoutSessionRequest,
    current_user: User = Depends(get_current_user),
):
    """Create a Stripe Checkout session for upgrading to Pro or Enterprise."""
    price_id = PLAN_PRICE_MAP.get(data.plan)
    if not price_id:
        raise HTTPException(status_code=400, detail=f"Invalid plan: {data.plan}")

    if not settings.STRIPE_SECRET_KEY or settings.STRIPE_SECRET_KEY.startswith("sk_test_your"):
        # Return mock response when Stripe is not configured
        return CheckoutSessionResponse(
            checkout_url="https://checkout.stripe.com/mock-session",
            session_id="cs_mock_session_id",
        )

    session = stripe.checkout.Session.create(
        customer_email=current_user.email,
        line_items=[{"price": price_id, "quantity": 1}],
        mode="subscription",
        success_url=data.success_url or f"{settings.FRONTEND_URL}/billing/success",
        cancel_url=data.cancel_url or f"{settings.FRONTEND_URL}/billing",
        metadata={"user_id": str(current_user.id)},
    )
    return CheckoutSessionResponse(checkout_url=session.url, session_id=session.id)


@router.post("/portal", response_model=PortalSessionResponse)
async def create_portal_session(current_user: User = Depends(get_current_user)):
    """Create a Stripe Customer Portal session for managing subscriptions."""
    if not current_user.stripe_customer_id:
        raise HTTPException(status_code=400, detail="No active Stripe subscription found")

    session = stripe.billing_portal.Session.create(
        customer=current_user.stripe_customer_id,
        return_url=f"{settings.FRONTEND_URL}/billing",
    )
    return PortalSessionResponse(portal_url=session.url)


@router.post("/webhook")
async def stripe_webhook(request: Request, stripe_signature: str = Header(None)):
    """Handle Stripe webhook events to sync subscription state."""
    payload = await request.body()
    try:
        event = stripe.Webhook.construct_event(
            payload, stripe_signature, settings.STRIPE_WEBHOOK_SECRET
        )
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid webhook signature")

    logger.info("stripe_webhook", event_type=event["type"])

    async with __import__("app.db.session", fromlist=["AsyncSessionLocal"]).AsyncSessionLocal() as db:
        await _handle_stripe_event(event, db)

    return {"received": True}


async def _handle_stripe_event(event: dict, db: AsyncSession):
    """Process Stripe webhook events and update subscription state."""
    event_type = event["type"]
    data = event["data"]["object"]

    if event_type in ("customer.subscription.updated", "customer.subscription.created"):
        stripe_sub_id = data["id"]
        customer_id = data["customer"]
        status_str = data["status"]
        price_id = data["items"]["data"][0]["price"]["id"]

        result = await db.execute(
            select(User).where(User.stripe_customer_id == customer_id)
        )
        user = result.scalar_one_or_none()
        if not user:
            return

        # Determine plan
        plan = "pro" if price_id == settings.STRIPE_PRO_PRICE_ID else "enterprise"
        user.role = UserRole(plan)

        sub_result = await db.execute(
            select(Subscription).where(Subscription.user_id == user.id)
        )
        sub = sub_result.scalar_one_or_none() or Subscription(user_id=user.id)
        sub.stripe_subscription_id = stripe_sub_id
        sub.stripe_price_id = price_id
        sub.plan = plan
        sub.status = SubscriptionStatus(status_str) if status_str in SubscriptionStatus._value2member_map_ else SubscriptionStatus.active
        sub.cancel_at_period_end = data.get("cancel_at_period_end", False)
        db.add(sub)
        await db.commit()
        logger.info("subscription_updated", user_id=str(user.id), plan=plan)

    elif event_type == "customer.subscription.deleted":
        customer_id = data["customer"]
        result = await db.execute(select(User).where(User.stripe_customer_id == customer_id))
        user = result.scalar_one_or_none()
        if user:
            user.role = UserRole.free
            await db.commit()


@router.get("/subscription", response_model=SubscriptionResponse)
async def get_subscription(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Subscription).where(Subscription.user_id == current_user.id))
    sub = result.scalar_one_or_none()
    if not sub:
        return SubscriptionResponse(plan="free", status="active", stripe_subscription_id=None,
                                    current_period_end=None, cancel_at_period_end=False)
    return SubscriptionResponse.model_validate(sub)


@router.get("/usage", response_model=UsageSummaryResponse)
async def get_usage(current_user: User = Depends(get_current_user)):
    plan = current_user.role.value
    limit = PLAN_LIMITS.get(plan, settings.FREE_ANALYSES_PER_MONTH)
    storage_limit = STORAGE_LIMITS.get(plan, settings.FREE_STORAGE_MB * 1024 * 1024)
    used = current_user.analyses_used_this_month
    return UsageSummaryResponse(
        plan=plan,
        analyses_used=used,
        analyses_limit=limit,
        storage_used_bytes=current_user.storage_used_bytes,
        storage_limit_bytes=storage_limit,
        analyses_remaining=max(0, limit - used),
        usage_percent=round((used / limit) * 100, 1) if limit < 999999 else 0.0,
    )
