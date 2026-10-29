import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.database import SessionLocal
from app.main import app
from app.models import User
from app.security import hash_password

EMAIL = "chpw-zm4yrk-guard@example.com"
PASSWORD = "old-pass-123"


def _cleanup():
    db = SessionLocal()
    try:
        db.query(User).filter_by(email=EMAIL).delete()
        db.commit()
    finally:
        db.close()


@pytest.fixture(autouse=True)
def user_id(monkeypatch):
    monkeypatch.setattr(settings, "jwt_secret", "test-secret-" + "x" * 32)
    _cleanup()
    db = SessionLocal()
    try:
        user = User(email=EMAIL, password_hash=hash_password(PASSWORD))
        db.add(user)
        db.commit()
        yield user.id
    finally:
        db.close()
        _cleanup()


def _stored_hash(user_id):
    db = SessionLocal()
    try:
        return db.get(User, user_id).password_hash
    finally:
        db.close()


def test_wrong_current_password_changes_nothing(user_id):
    client = TestClient(app)
    access = client.post(
        "/api/auth/login", json={"email": EMAIL, "password": PASSWORD}
    ).json()["access_token"]
    before = _stored_hash(user_id)

    resp = client.post(
        "/api/auth/change-password",
        json={"current_password": "not-it-123", "new_password": "new-pass-456"},
        headers={"Authorization": f"Bearer {access}"},
    )

    assert resp.status_code == 400
    assert resp.json() == {"detail": "Current password is incorrect"}
    assert _stored_hash(user_id) == before
    login = TestClient(app).post("/api/auth/login", json={"email": EMAIL, "password": PASSWORD})
    assert login.status_code == 200
    assert client.post("/api/auth/refresh").status_code == 200
