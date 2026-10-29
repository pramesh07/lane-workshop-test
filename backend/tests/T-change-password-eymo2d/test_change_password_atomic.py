import pytest
from fastapi.testclient import TestClient

from app import tokens
from app.config import settings
from app.database import SessionLocal
from app.main import app
from app.models import RefreshToken, User
from app.security import hash_password

EMAIL_PREFIX = "chpw-eymo2d-atomic-"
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
        user = User(email=email, password_hash=hash_password(OLD_PASSWORD))
        db.add(user)
        db.commit()
        return user.id
    finally:
        db.close()


def _login(email, password=OLD_PASSWORD):
    client = TestClient(app)
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    return client, resp


def test_a_failed_write_leaves_the_password_and_sessions_unchanged(monkeypatch):
    email_a = f"{EMAIL_PREFIX}a@example.com"
    email_b = f"{EMAIL_PREFIX}b@example.com"
    _create_user(email_a)
    user_b = _create_user(email_b)
    client_a, login_a = _login(email_a)
    client_b, _ = _login(email_b)
    db = SessionLocal()
    try:
        taken_jti = db.query(RefreshToken).filter_by(user_id=user_b).one().jti
    finally:
        db.close()

    real_create = tokens.create_refresh_token

    def create_with_taken_jti(user_id, now=None):
        token, _jti, expires_at = real_create(user_id, now=now)
        return token, taken_jti, expires_at

    monkeypatch.setattr(tokens, "create_refresh_token", create_with_taken_jti)
    failing = TestClient(app, raise_server_exceptions=False)
    resp = failing.post(
        "/api/auth/change-password",
        json={"current_password": OLD_PASSWORD, "new_password": NEW_PASSWORD},
        headers={"Authorization": f"Bearer {login_a.json()['access_token']}"},
    )
    monkeypatch.setattr(tokens, "create_refresh_token", real_create)

    assert resp.status_code == 500
    assert _login(email_a, OLD_PASSWORD)[1].status_code == 200
    assert _login(email_a, NEW_PASSWORD)[1].status_code == 401
    assert client_a.post("/api/auth/refresh").status_code == 200
    assert client_b.post("/api/auth/refresh").status_code == 200
