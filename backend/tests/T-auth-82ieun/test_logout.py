from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import RefreshToken
from app.tokens import REFRESH, decode_token


def _client():
    return TestClient(app)


def _login(user):
    resp = _client().post(
        "/api/auth/login", json={"email": user.email, "password": "tester-pass"}
    )
    assert resp.status_code == 200
    return resp.cookies["refresh_token"]


def _post(path, cookie_value=None):
    headers = {"Cookie": f"refresh_token={cookie_value}"} if cookie_value is not None else {}
    return _client().post(path, headers=headers)


def _assert_logged_out(resp):
    assert resp.status_code == 204
    cookie = resp.headers["set-cookie"]
    assert cookie.startswith("refresh_token=")
    assert "Max-Age=0" in cookie
    assert "Path=/api/auth" in cookie


def test_logout_revokes_refresh_token(auth_user):
    r1 = _login(auth_user)

    _assert_logged_out(_post("/api/auth/logout", r1))

    db = SessionLocal()
    try:
        row = db.get(RefreshToken, decode_token(r1, REFRESH)["jti"])
        assert row.revoked_at is not None
    finally:
        db.close()

    assert _post("/api/auth/refresh", r1).status_code == 401


def test_logout_is_idempotent_and_never_fails(auth_user):
    _assert_logged_out(_post("/api/auth/logout"))
    _assert_logged_out(_post("/api/auth/logout", "not-a-jwt"))

    r1 = _login(auth_user)
    _assert_logged_out(_post("/api/auth/logout", r1))
    _assert_logged_out(_post("/api/auth/logout", r1))
