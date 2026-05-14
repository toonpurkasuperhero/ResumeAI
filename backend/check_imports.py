from app.core.config import settings
from app.core.security import create_access_token, hash_password
from app.db.session import Base
from app.models import User, Subscription, ResumeAnalysis, AuditLog, Referral
from app.schemas.user import UserRegisterRequest, TokenResponse
from app.schemas.resume import ResumeAnalysisResponse
from app.schemas.billing import UsageSummaryResponse

print("[runtime] All imports OK")
print(f"  APP_NAME={settings.APP_NAME}")
print(f"  DB tables: {[t for t in Base.metadata.tables]}")
tok = create_access_token("test-user-id")
print(f"  JWT token created: {tok[:30]}...")
