from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import get_settings

settings = get_settings()
pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")


def _truncate(plain: str) -> str:
    return plain.encode()[:72].decode(errors="ignore")


def hash_password(plain: str) -> str:
    return pwd_ctx.hash(_truncate(plain))


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_ctx.verify(_truncate(plain), hashed)


def create_access_token(subject: str, ttl_minutes: Optional[int] = None) -> str:
    expires = datetime.now(timezone.utc) + timedelta(
        minutes=ttl_minutes or settings.jwt_ttl_minutes
    )
    payload = {"sub": subject, "exp": expires}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> Optional[str]:
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        return payload.get("sub")
    except JWTError:
        return None
