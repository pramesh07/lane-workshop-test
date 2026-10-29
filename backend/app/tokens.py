import uuid
from datetime import UTC, datetime, timedelta

import jwt

from app.config import settings

ACCESS = "access"
REFRESH = "refresh"


class InvalidToken(Exception):
    pass


def utcnow() -> datetime:
    return datetime.now(UTC)


def _encode(claims: dict) -> str:
    if not settings.jwt_secret:
        raise RuntimeError("JWT_SECRET is not configured")
    return jwt.encode(claims, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def create_access_token(user_id: uuid.UUID, now: datetime | None = None) -> str:
    now = now or utcnow()
    expires_at = now + timedelta(minutes=settings.access_token_expire_minutes)
    return _encode({"sub": str(user_id), "type": ACCESS, "iat": now, "exp": expires_at})


def create_refresh_token(
    user_id: uuid.UUID, now: datetime | None = None
) -> tuple[str, str, datetime]:
    """Returns (token, jti, expires_at)."""
    now = now or utcnow()
    jti = uuid.uuid4().hex
    expires_at = now + timedelta(days=settings.refresh_token_expire_days)
    token = _encode(
        {"sub": str(user_id), "type": REFRESH, "jti": jti, "iat": now, "exp": expires_at}
    )
    return token, jti, expires_at


def decode_token(token: str, expected_type: str, now: datetime | None = None) -> dict:
    """Verify signature, type and expiry (against the injected clock); return the claims."""
    if not settings.jwt_secret:
        raise InvalidToken("JWT_SECRET is not configured")
    now = now or utcnow()
    try:
        claims = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
            options={"verify_exp": False, "verify_iat": False, "require": ["sub", "type", "exp"]},
        )
    except jwt.PyJWTError as exc:
        raise InvalidToken(str(exc)) from exc
    if claims["type"] != expected_type:
        raise InvalidToken("wrong token type")
    if claims["exp"] <= now.timestamp():
        raise InvalidToken("token expired")
    return claims
