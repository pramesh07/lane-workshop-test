from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import RefreshToken
from app.tokens import decode_token, REFRESH


def _client():
    return TestClient(app)


def _login(user):
    resp = _client().post(
        "/api/auth/login", json={"email": user.email, "password": "tester-pass"}
    )
    assert resp.status_code == 200
    return resp.cookies["refresh_token"]


def _refresh(cookie_value=None):
    headers = {"Cookie": f"refresh_token={cookie_value}"} if cookie_value is not None else {}
    return _client().post("/api/auth/refresh", headers=headers)


def test_refresh_rotates_token(auth_user):
    r1 = _login(auth_user)

    resp = _refresh(r1)

    assert resp.status_code == 200
    body = resp.json()
    assert set(body) == {"access_token", "token_type", "expires_in"}
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == 15 * 60

    tasks = _client().get(
        "/api/tasks", headers={"Authorization": f"Bearer {body['access_token']}"}
    )
    assert tasks.status_code == 200

    r2 = resp.cookies["refresh_token"]
    assert r2 and r2 != r1
    cookie = resp.headers["set-cookie"]
    assert "HttpOnly" in cookie and "Path=/api/auth" in cookie

    db = SessionLocal()
    try:
        old = db.get(RefreshToken, decode_token(r1, REFRESH)["jti"])
        assert old.revoked_at is not None
        assert db.query(RefreshToken).filter_by(user_id=auth_user.id).count() == 2
    finally:
        db.close()


def _assert_rejected(resp):
    assert resp.status_code == 401
    assert resp.json() == {"detail": "Invalid refresh token"}
    cookie = resp.headers["set-cookie"]
    assert cookie.startswith("refresh_token=")
    assert "Max-Age=0" in cookie
    assert "Path=/api/auth" in cookie


def test_rotated_token_cannot_be_reused(auth_user):
    r1 = _login(auth_user)
    assert _refresh(r1).status_code == 200

    _assert_rejected(_refresh(r1))


def test_invalid_refresh_tokens_are_rejected(auth_user):
    import jwt as pyjwt
    from datetime import UTC, datetime, timedelta

    from app.dependencies import get_now
    from app.tokens import create_access_token

    _assert_rejected(_refresh())
    _assert_rejected(_refresh("not-a-jwt"))

    forged = pyjwt.encode(
        {
            "sub": str(auth_user.id),
            "type": "refresh",
            "jti": "forged",
            "exp": datetime.now(UTC) + timedelta(days=1),
        },
        "wrong-secret-" + "z" * 32,
        algorithm="HS256",
    )
    _assert_rejected(_refresh(forged))

    _assert_rejected(_refresh(create_access_token(auth_user.id)))

    r1 = _login(auth_user)
    app.dependency_overrides[get_now] = lambda: datetime.now(UTC) + timedelta(days=8)
    try:
        expired = _refresh(r1)
    finally:
        app.dependency_overrides.pop(get_now, None)
    _assert_rejected(expired)

    r2 = _login(auth_user)
    db = SessionLocal()
    try:
        user = db.get(type(auth_user), auth_user.id)
        user.is_active = False
        db.commit()
        _assert_rejected(_refresh(r2))
    finally:
        db.close()


def test_refresh_flow_end_to_end(auth_user):
    original = _login(auth_user)

    refreshed = _refresh(original)
    assert refreshed.status_code == 200
    access_token = refreshed.json()["access_token"]

    tasks = _client().get("/api/tasks", headers={"Authorization": f"Bearer {access_token}"})
    assert tasks.status_code == 200

    _assert_rejected(_refresh(original))
