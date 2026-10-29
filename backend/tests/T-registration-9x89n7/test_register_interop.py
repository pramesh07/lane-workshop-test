import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.database import SessionLocal
from app.main import app
from app.models import User

PASSWORD = "s3cret-pass"
EMAIL = "reg-9x89n7-interop@example.com"


def _client():
    return TestClient(app)


def _cleanup():
    db = SessionLocal()
    try:
        db.query(User).filter(User.email.ilike("%reg-9x89n7-interop%")).delete(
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


def _post(path, cookie_value=None, **kwargs):
    headers = {"Cookie": f"refresh_token={cookie_value}"} if cookie_value else {}
    return _client().post(path, headers=headers, **kwargs)


def test_registered_account_works_with_login_refresh_logout():
    registered = _post("/api/auth/register", json={"email": EMAIL, "password": PASSWORD})
    assert registered.status_code == 201

    login = _post("/api/auth/login", json={"email": EMAIL.upper(), "password": PASSWORD})
    assert login.status_code == 200

    refreshed = _post("/api/auth/refresh", registered.cookies["refresh_token"])
    assert refreshed.status_code == 200

    logout = _post("/api/auth/logout", refreshed.cookies["refresh_token"])
    assert logout.status_code == 204
