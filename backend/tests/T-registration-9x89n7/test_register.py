import logging

import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.database import SessionLocal
from app.main import app
from app.models import RefreshToken, Task, User
from app.security import verify_password

PASSWORD = "s3cret-pass"
EMAIL_PREFIX = "reg-9x89n7-"


def _client():
    return TestClient(app)


def _cleanup():
    db = SessionLocal()
    try:
        db.query(User).filter(User.email.ilike(f"%{EMAIL_PREFIX}%")).delete(
            synchronize_session=False
        )
        db.query(Task).filter(Task.title.like(f"{EMAIL_PREFIX}%")).delete(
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


def _register(email, password=PASSWORD):
    return _client().post("/api/auth/register", json={"email": email, "password": password})


def test_register_creates_user_and_signs_in(caplog):
    caplog.set_level(logging.DEBUG)
    email = f"{EMAIL_PREFIX}a@example.com"

    resp = _register(email)

    assert resp.status_code == 201
    body = resp.json()
    assert set(body) == {"access_token", "token_type", "expires_in"}
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == settings.access_token_expire_minutes * 60

    cookie = resp.headers["set-cookie"]
    assert cookie.startswith("refresh_token=")
    assert "HttpOnly" in cookie
    assert "Path=/api/auth" in cookie
    assert "samesite=lax" in cookie.lower()
    assert f"Max-Age={settings.refresh_token_expire_days * 24 * 60 * 60}" in cookie

    db = SessionLocal()
    try:
        users = db.query(User).filter_by(email=email).all()
        assert len(users) == 1
        user = users[0]
        assert user.is_active
        assert user.password_hash != PASSWORD
        assert verify_password(PASSWORD, user.password_hash)
        assert db.query(RefreshToken).filter_by(user_id=user.id).count() == 1
        password_hash = user.password_hash
        user_id = str(user.id)
    finally:
        db.close()

    assert "password" not in resp.text
    assert password_hash not in resp.text
    for record in caplog.records:
        message = record.getMessage()
        assert PASSWORD not in message
        assert password_hash not in message

    auth = {"Authorization": f"Bearer {body['access_token']}"}
    me = _client().get("/api/auth/me", headers=auth)
    assert me.status_code == 200
    assert me.json() == {"id": user_id, "email": email}

    created = _client().post(
        "/api/tasks", headers=auth, json={"title": f"{EMAIL_PREFIX}first task"}
    )
    assert created.status_code == 201
    listed = _client().get("/api/tasks", headers=auth)
    assert listed.status_code == 200
    assert created.json()["id"] in [t["id"] for t in listed.json()]


def test_register_normalises_email():
    resp = _register("  Reg-9x89n7-B@Example.COM ")

    assert resp.status_code == 201
    expected = f"{EMAIL_PREFIX}b@example.com"
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email.like(f"{EMAIL_PREFIX}%")).one()
        assert user.email == expected
        assert user.is_active
    finally:
        db.close()

    me = _client().get(
        "/api/auth/me", headers={"Authorization": f"Bearer {resp.json()['access_token']}"}
    )
    assert me.json()["email"] == expected
