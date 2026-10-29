import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.database import SessionLocal
from app.main import app
from app.models import Task, User
from app.security import hash_password, verify_password

EMAIL_PREFIX = "chpw-eymo2d-"
OLD_PASSWORD = "old-pass-123"
NEW_PASSWORD = "new-pass-456"


def _cleanup():
    db = SessionLocal()
    try:
        db.query(User).filter(User.email.like(f"{EMAIL_PREFIX}%")).delete(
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


def _create_user(email, password=OLD_PASSWORD):
    db = SessionLocal()
    try:
        user = User(email=email, password_hash=hash_password(password))
        db.add(user)
        db.commit()
        return user.id
    finally:
        db.close()


def _stored_hash(user_id):
    db = SessionLocal()
    try:
        return db.get(User, user_id).password_hash
    finally:
        db.close()


def _login(client, email, password=OLD_PASSWORD):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def _change(client, access_token, current=OLD_PASSWORD, new=NEW_PASSWORD):
    return client.post(
        "/api/auth/change-password",
        json={"current_password": current, "new_password": new},
        headers={"Authorization": f"Bearer {access_token}"},
    )


def test_change_password_signs_in_with_the_new_password():
    email = f"{EMAIL_PREFIX}a@example.com"
    user_id = _create_user(email)
    old_hash = _stored_hash(user_id)
    client = TestClient(app)
    access = _login(client, email).json()["access_token"]

    resp = _change(client, access)

    assert resp.status_code == 200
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

    new_hash = _stored_hash(user_id)
    assert new_hash != old_hash
    assert new_hash != NEW_PASSWORD
    assert verify_password(NEW_PASSWORD, new_hash)
    assert not verify_password(OLD_PASSWORD, new_hash)
    assert "password" not in resp.text
    assert new_hash not in resp.text

    assert _login(TestClient(app), email, NEW_PASSWORD).status_code == 200
    assert _login(TestClient(app), email, OLD_PASSWORD).status_code == 401

    auth = {"Authorization": f"Bearer {body['access_token']}"}
    me = client.get("/api/auth/me", headers=auth)
    assert me.status_code == 200
    assert me.json() == {"id": str(user_id), "email": email}
    assert client.get("/api/tasks", headers=auth).status_code == 200
