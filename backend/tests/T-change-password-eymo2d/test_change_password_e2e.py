import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.database import SessionLocal
from app.main import app
from app.models import Task, User
from app.security import hash_password

EMAIL_PREFIX = "chpw-eymo2d-e2e-"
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


def test_e2e_change_password_signs_out_the_other_browser():
    email = f"{EMAIL_PREFIX}a@example.com"
    db = SessionLocal()
    try:
        db.add(User(email=email, password_hash=hash_password(OLD_PASSWORD)))
        db.commit()
    finally:
        db.close()

    browser_1 = TestClient(app)
    browser_2 = TestClient(app)
    credentials = {"email": email, "password": OLD_PASSWORD}
    access_1 = browser_1.post("/api/auth/login", json=credentials).json()["access_token"]
    assert browser_2.post("/api/auth/login", json=credentials).status_code == 200

    changed = browser_1.post(
        "/api/auth/change-password",
        json={"current_password": OLD_PASSWORD, "new_password": NEW_PASSWORD},
        headers={"Authorization": f"Bearer {access_1}"},
    )
    assert changed.status_code == 200

    assert browser_2.post("/api/auth/refresh").status_code == 401
    assert browser_1.post("/api/auth/refresh").status_code == 200

    other = TestClient(app)
    assert other.post(
        "/api/auth/login", json={"email": email, "password": NEW_PASSWORD}
    ).status_code == 200
    assert other.post("/api/auth/login", json=credentials).status_code == 401

    auth = {"Authorization": f"Bearer {changed.json()['access_token']}"}
    title = f"{EMAIL_PREFIX}task"
    assert browser_1.post("/api/tasks", json={"title": title}, headers=auth).status_code == 201
    listed = browser_1.get("/api/tasks", headers=auth)
    assert listed.status_code == 200
    assert title in [task["title"] for task in listed.json()]
