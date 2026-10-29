import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.database import SessionLocal
from app.main import app
from app.models import User
from app.seed import seed_default_user

SEED_EMAIL = "chpw-eymo2d-seed@example.com"
SEED_PASSWORD = "seed-pass-123"
NEW_PASSWORD = "new-pass-456"


def _cleanup():
    db = SessionLocal()
    try:
        db.query(User).filter_by(email=SEED_EMAIL).delete()
        db.commit()
    finally:
        db.close()


@pytest.fixture(autouse=True)
def clean_users(monkeypatch):
    monkeypatch.setattr(settings, "jwt_secret", "test-secret-" + "x" * 32)
    _cleanup()
    yield
    _cleanup()


def _seed():
    db = SessionLocal()
    try:
        seed_default_user(db, SEED_EMAIL, SEED_PASSWORD)
    finally:
        db.close()


def _login(password):
    return TestClient(app).post(
        "/api/auth/login", json={"email": SEED_EMAIL, "password": password}
    )


def test_seeded_user_keeps_a_changed_password_after_reseed():
    _seed()
    access = _login(SEED_PASSWORD).json()["access_token"]
    changed = TestClient(app).post(
        "/api/auth/change-password",
        json={"current_password": SEED_PASSWORD, "new_password": NEW_PASSWORD},
        headers={"Authorization": f"Bearer {access}"},
    )
    assert changed.status_code == 200

    _seed()

    assert _login(NEW_PASSWORD).status_code == 200
    assert _login(SEED_PASSWORD).status_code == 401
