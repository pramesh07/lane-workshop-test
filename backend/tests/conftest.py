import pytest

import app.models  # noqa: F401  (registers tables on Base.metadata)
from app.config import settings
from app.database import Base, SessionLocal, engine
from app.models import User
from app.security import hash_password
from app.tokens import create_access_token

TEST_JWT_SECRET = "test-secret-" + "x" * 32
AUTH_USER_EMAIL = "tester@example.com"


@pytest.fixture(scope="session", autouse=True)
def create_tables():
    Base.metadata.create_all(bind=engine)


@pytest.fixture
def auth_user(monkeypatch):
    """An active user, with JWT_SECRET configured for the test."""
    monkeypatch.setattr(settings, "jwt_secret", TEST_JWT_SECRET)
    db = SessionLocal()
    db.query(User).filter_by(email=AUTH_USER_EMAIL).delete()
    user = User(email=AUTH_USER_EMAIL, password_hash=hash_password("tester-pass"))
    db.add(user)
    db.commit()
    db.refresh(user)
    yield user
    db.query(User).filter_by(email=AUTH_USER_EMAIL).delete()
    db.commit()
    db.close()


@pytest.fixture
def auth_headers(auth_user):
    return {"Authorization": f"Bearer {create_access_token(auth_user.id)}"}
