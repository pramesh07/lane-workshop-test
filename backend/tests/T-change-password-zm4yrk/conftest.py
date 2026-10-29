import pytest
from chpw_zm4yrk_helpers import EMAIL_PREFIX, create_user, login
from fastapi.testclient import TestClient

from app.config import settings
from app.database import SessionLocal
from app.main import app
from app.models import User


def _cleanup():
    db = SessionLocal()
    try:
        db.query(User).filter(User.email.like(f"{EMAIL_PREFIX}%")).delete(
            synchronize_session=False
        )
        db.commit()
    finally:
        db.close()


@pytest.fixture(autouse=True)
def clean_users(monkeypatch):
    monkeypatch.setattr(settings, "jwt_secret", "test-secret-" + "x" * 32)
    _cleanup()
    yield
    _cleanup()


@pytest.fixture
def signed_in():
    """A fresh user signed in with OLD_PASSWORD: (client, access_token, user_id, email)."""
    user_id, email = create_user()
    client = TestClient(app)
    access = login(client, email).json()["access_token"]
    return client, access, user_id, email
