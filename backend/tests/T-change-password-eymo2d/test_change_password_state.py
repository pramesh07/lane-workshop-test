import logging
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.database import SessionLocal
from app.main import app
from app.models import RefreshToken, User
from app.security import hash_password
from app.tokens import utcnow

EMAIL_PREFIX = "chpw-eymo2d-state-"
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


def _snapshot(user_id):
    db = SessionLocal()
    try:
        user = db.get(User, user_id)
        return {
            "email": user.email,
            "password_hash": user.password_hash,
            "is_active": user.is_active,
            "created_at": user.created_at,
        }
    finally:
        db.close()


def _change(client, email):
    access = client.post(
        "/api/auth/login", json={"email": email, "password": OLD_PASSWORD}
    ).json()["access_token"]
    return client.post(
        "/api/auth/change-password",
        json={"current_password": OLD_PASSWORD, "new_password": NEW_PASSWORD},
        headers={"Authorization": f"Bearer {access}"},
    )


def test_only_the_callers_password_hash_changes():
    user_a = _create_user(f"{EMAIL_PREFIX}a@example.com")
    user_b = _create_user(f"{EMAIL_PREFIX}b@example.com")
    before_a, before_b = _snapshot(user_a), _snapshot(user_b)

    assert _change(TestClient(app), f"{EMAIL_PREFIX}a@example.com").status_code == 200

    after_a = _snapshot(user_a)
    assert after_a["password_hash"] != before_a["password_hash"]
    assert {k: v for k, v in after_a.items() if k != "password_hash"} == {
        k: v for k, v in before_a.items() if k != "password_hash"
    }
    assert _snapshot(user_b) == before_b


def test_already_revoked_sessions_keep_their_revocation_time():
    email = f"{EMAIL_PREFIX}a@example.com"
    user_id = _create_user(email)
    revoked_at = utcnow() - timedelta(days=1)
    db = SessionLocal()
    try:
        db.add(
            RefreshToken(
                jti="chpw-eymo2d-old",
                user_id=user_id,
                expires_at=utcnow() + timedelta(days=1),
                revoked_at=revoked_at,
            )
        )
        db.commit()
    finally:
        db.close()

    assert _change(TestClient(app), email).status_code == 200

    db = SessionLocal()
    try:
        assert db.get(RefreshToken, "chpw-eymo2d-old").revoked_at == revoked_at
    finally:
        db.close()


def test_cookie_is_secure_when_configured(monkeypatch):
    monkeypatch.setattr(settings, "refresh_cookie_secure", True)
    email = f"{EMAIL_PREFIX}a@example.com"
    _create_user(email)

    resp = _change(TestClient(app, base_url="https://testserver"), email)

    assert resp.status_code == 200
    assert "Secure" in resp.headers["set-cookie"]


def test_no_log_line_carries_a_password_or_hash(caplog):
    caplog.set_level(logging.DEBUG)
    email = f"{EMAIL_PREFIX}a@example.com"
    user_id = _create_user(email)

    assert _change(TestClient(app), email).status_code == 200

    new_hash = _snapshot(user_id)["password_hash"]
    for secret in (OLD_PASSWORD, NEW_PASSWORD, new_hash):
        assert secret not in caplog.text
