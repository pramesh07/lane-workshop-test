import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.database import SessionLocal
from app.main import app
from app.models import RefreshToken, User
from app.security import hash_password

client = TestClient(app)


def _clear(session):
    session.query(RefreshToken).delete()
    session.query(User).delete()
    session.commit()


@pytest.fixture(autouse=True)
def db(monkeypatch):
    monkeypatch.setattr(settings, "jwt_secret", "test-secret-" + "x" * 32)
    session = SessionLocal()
    _clear(session)
    yield session
    _clear(session)
    session.close()


def _add_user(db, email="admin@example.com", password="s3cret-pass", is_active=True):
    user = User(email=email, password_hash=hash_password(password), is_active=is_active)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def test_login_returns_access_token_and_sets_refresh_cookie(db):
    user = _add_user(db)

    resp = client.post(
        "/api/auth/login", json={"email": "admin@example.com", "password": "s3cret-pass"}
    )

    assert resp.status_code == 200
    body = resp.json()
    assert set(body) == {"access_token", "token_type", "expires_in"}
    assert body["access_token"]
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == 15 * 60

    cookie = resp.headers["set-cookie"]
    assert cookie.startswith("refresh_token=")
    assert "HttpOnly" in cookie
    assert "samesite=lax" in cookie.lower()
    assert "Path=/api/auth" in cookie
    assert "Max-Age=604800" in cookie

    assert db.query(RefreshToken).filter_by(user_id=user.id).count() == 1

    mixed_case = client.post(
        "/api/auth/login", json={"email": "ADMIN@Example.COM", "password": "s3cret-pass"}
    )
    assert mixed_case.status_code == 200

    missing = client.post("/api/auth/login", json={"email": "admin@example.com"})
    assert missing.status_code == 422


def test_failed_logins_are_indistinguishable_and_leak_nothing(db):
    active = _add_user(db)
    _add_user(db, email="inactive@example.com", password="inactive-pass", is_active=False)

    attempts = [
        {"email": "admin@example.com", "password": "wrong-pass"},
        {"email": "nobody@example.com", "password": "s3cret-pass"},
        {"email": "inactive@example.com", "password": "inactive-pass"},
        {"email": "admin@example.com", "password": "p" * 100},
    ]
    for credentials in attempts:
        resp = client.post("/api/auth/login", json=credentials)
        assert resp.status_code == 401, credentials
        assert resp.json() == {"detail": "Invalid email or password"}
        assert "set-cookie" not in resp.headers

    ok = client.post(
        "/api/auth/login", json={"email": "admin@example.com", "password": "s3cret-pass"}
    )
    assert "s3cret-pass" not in ok.text
    assert active.password_hash not in ok.text
    assert db.query(RefreshToken).count() == 1


def test_seeded_user_can_login_and_fetch_current_user(db, monkeypatch):
    monkeypatch.setattr(settings, "seed_user_email", "seeded@example.com")
    monkeypatch.setattr(settings, "seed_user_password", "seeded-pass")

    with TestClient(app) as live:
        login = live.post(
            "/api/auth/login", json={"email": "seeded@example.com", "password": "seeded-pass"}
        )
        assert login.status_code == 200
        access_token = login.json()["access_token"]

        me = live.get("/api/auth/me", headers={"Authorization": f"Bearer {access_token}"})
        assert me.status_code == 200
        user = db.query(User).filter_by(email="seeded@example.com").one()
        assert me.json() == {"id": str(user.id), "email": "seeded@example.com"}

        anonymous = live.get("/api/auth/me")
        assert anonymous.status_code == 401
        assert anonymous.json() == {"detail": "Not authenticated"}
        assert anonymous.headers["www-authenticate"] == "Bearer"
