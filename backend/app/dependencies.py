from datetime import datetime

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app import crud, tokens
from app.database import get_db
from app.models import User

bearer_scheme = HTTPBearer(auto_error=False)


def get_now() -> datetime:
    """Clock port — overridden in tests via app.dependency_overrides."""
    return tokens.utcnow()


def _unauthenticated() -> HTTPException:
    return HTTPException(
        status_code=401,
        detail="Not authenticated",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
    now: datetime = Depends(get_now),
) -> User:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise _unauthenticated()
    try:
        claims = tokens.decode_token(credentials.credentials, tokens.ACCESS, now=now)
        user = crud.get_user(db, claims["sub"])
    except (tokens.InvalidToken, ValueError):
        raise _unauthenticated()
    if user is None or not user.is_active:
        raise _unauthenticated()
    return user
