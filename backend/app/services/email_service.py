"""
Email service: SendGrid dynamic templates for verification, onboarding sequences.
"""
import structlog
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, To

from app.core.config import settings

logger = structlog.get_logger(__name__)


def _get_sg():
    return SendGridAPIClient(api_key=settings.SENDGRID_API_KEY)


def _send(to_email: str, template_id: str, dynamic_data: dict) -> bool:
    """Send a SendGrid dynamic template email. Returns True on success."""
    if not settings.SENDGRID_API_KEY or settings.SENDGRID_API_KEY.startswith("SG.your"):
        logger.warning("sendgrid_not_configured", to=to_email, template=template_id)
        return False

    message = Mail(from_email=settings.SENDGRID_FROM_EMAIL, to_emails=to_email)
    message.template_id = template_id
    message.dynamic_template_data = dynamic_data

    try:
        response = _get_sg().send(message)
        logger.info("email_sent", to=to_email, template=template_id, status=response.status_code)
        return True
    except Exception as e:
        logger.error("email_send_error", to=to_email, error=str(e))
        return False


def send_verification_email(to_email: str, token: str) -> bool:
    verify_url = f"{settings.FRONTEND_URL}/verify-email?token={token}"
    return _send(
        to_email,
        settings.SENDGRID_WELCOME_TEMPLATE_ID or "d-mock-welcome-template",
        {"verify_url": verify_url, "app_name": settings.APP_NAME},
    )


def send_welcome_email(to_email: str, full_name: str) -> bool:
    return _send(
        to_email,
        settings.SENDGRID_WELCOME_TEMPLATE_ID or "d-mock-welcome-template",
        {"full_name": full_name or "there", "app_name": settings.APP_NAME},
    )


def send_upgrade_nudge_email(to_email: str, usage_percent: float) -> bool:
    return _send(
        to_email,
        settings.SENDGRID_UPGRADE_TEMPLATE_ID or "d-mock-upgrade-template",
        {
            "usage_percent": usage_percent,
            "upgrade_url": f"{settings.FRONTEND_URL}/billing",
            "app_name": settings.APP_NAME,
        },
    )
