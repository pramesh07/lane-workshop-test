import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.database import SessionLocal
from app.main import app
from app.models import User
from app.security import hash_password

EMAIL_PREFIX = "chpw-eymo2d-sessions-"
OLD_PASSWORD = "old-pass-123"
NEW_PASSWORD = "new-pass-456"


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


def _create_user(email):
    db = SessionLocal()
    try:
        db.add(User(email=email, password_hash=hash_password(OLD_PASSWORD)))
        db.commit()
    finally:
        db.close()


def _login(client, email):
    return client.post("/api/auth/login", json={"email": email, "password": OLD_PASSWORD})


def test_change_revokes_every_prior_session_of_the_user_only():
    email_a = f"{EMAIL_PREFIX}a@example.com"
    email_b = f"{EMAIL_PREFIX}b@example.com"
    _create_user(email_a)
    _create_user(email_b)
    a_first, a_second, b_only = TestClient(app), TestClient(app), TestClient(app)
    access = _login(a_first, email_a).json()["access_token"]
    assert _login(a_second, email_a).status_code == 200
    assert _login(b_only, email_b).status_code == 200

    changer = TestClient(app)
    resp = changer.post(
        "/api/auth/change-password",
        json={"current_password": OLD_PASSWORD, "new_password": NEW_PASSWORD},
        headers={"Authorization": f"Bearer {access}"},
    )
    assert resp.status_code == 200

    assert a_first.post("/api/auth/refresh").status_code == 401
    assert a_second.post("/api/auth/refresh").status_code == 401
    assert changer.post("/api/auth/refresh").status_code == 200
    assert b_only.post("/api/auth/refresh").status_code == 200
