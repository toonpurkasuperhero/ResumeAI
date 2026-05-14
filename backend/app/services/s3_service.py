"""
S3 service: presigned URLs for upload, file metadata storage.
"""
import structlog
import boto3
from botocore.exceptions import ClientError

from app.core.config import settings

logger = structlog.get_logger(__name__)

_s3_client = None


def _get_s3():
    global _s3_client
    if _s3_client is None:
        _s3_client = boto3.client(
            "s3",
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_S3_REGION,
        )
    return _s3_client


def generate_presigned_upload_url(s3_key: str, expires_in: int = 3600) -> str:
    """Generate a presigned URL for direct browser-to-S3 upload."""
    if not settings.AWS_ACCESS_KEY_ID or settings.AWS_ACCESS_KEY_ID.startswith("your-"):
        logger.warning("s3_not_configured", msg="Returning mock presigned URL")
        return f"https://{settings.AWS_S3_BUCKET}.s3.amazonaws.com/{s3_key}?mock=true"

    try:
        url = _get_s3().generate_presigned_url(
            "put_object",
            Params={
                "Bucket": settings.AWS_S3_BUCKET,
                "Key": s3_key,
                "ContentType": "application/octet-stream",
            },
            ExpiresIn=expires_in,
        )
        return url
    except ClientError as e:
        logger.error("s3_presigned_url_error", error=str(e))
        raise


def get_public_url(s3_key: str) -> str:
    """Return the public CloudFront or S3 URL for a given key."""
    if settings.CLOUDFRONT_URL:
        return f"{settings.CLOUDFRONT_URL}/{s3_key}"
    return f"https://{settings.AWS_S3_BUCKET}.s3.{settings.AWS_S3_REGION}.amazonaws.com/{s3_key}"


def delete_object(s3_key: str) -> None:
    """Delete an object from S3."""
    try:
        _get_s3().delete_object(Bucket=settings.AWS_S3_BUCKET, Key=s3_key)
    except ClientError as e:
        logger.error("s3_delete_error", error=str(e), key=s3_key)
