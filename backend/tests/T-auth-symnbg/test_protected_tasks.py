import uuid
from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.dependencies import get_now
from app.main import app
from app.models import User
from app.security import hash_password
from app.tokens import create_access_token, create_refresh_token

client = TestClient(app)

NOT_AUTHENTICATED = {"detail": "Not authenticated"}
SOME_ID = str(uuid.uuid4())
TASK_ROUTES = [
    ("get", "/api/tasks", None),
    ("post", "/api/tasks", {"title": "x"}),
    ("get", "/api/tasks/export", None),
    ("get", f"/api/tasks/{SOME_ID}", None),
    ("put", f"/api/tasks/{SOME_ID}", {"title": "x"}),
    ("patch", f"/api/tasks/{SOME_ID}/move", {"status": "done", "position": 1}),
    ("delete", f"/api/tasks/{SOME_ID}", None),
]


def _assert_rejected(resp):
    assert resp.status_code == 401
    assert resp.json() == NOT_AUTHENTICATED
    assert resp.headers["www-authenticate"] == "Bearer"


@pytest.mark.parametrize(("method", "path", "body"), TASK_ROUTES)
def test_task_routes_reject_missing_token(method, path, body):
    resp = client.request(method, path, json=body)
    _assert_rejected(resp)


@pytest.fixture
def inactive_user(auth_user):
    db = SessionLocal()
    user = User(
        email="inactive-tester@example.com",
        password_hash=hash_password("x"),
        is_active=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    yield user
    db.delete(user)
    db.commit()
    db.close()


def test_task_routes_reject_invalid_tokens(auth_user, inactive_user):
    valid = create_access_token(auth_user.id)
    refresh, _jti, _exp = create_refresh_token(auth_user.id)
    forged = jwt.encode(
        {
            "sub": str(auth_user.id),
            "type": "access",
            "exp": datetime.now(UTC) + timedelta(minutes=5),
        },
        "wrong-secret-" + "z" * 32,
        algorithm="HS256",
    )
    bad_headers = [
        {"Authorization": f"Basic {valid}"},
        {"Authorization": "Bearer not-a-jwt"},
        {"Authorization": f"Bearer {forged}"},
        {"Authorization": f"Bearer {refresh}"},
        {"Authorization": f"Bearer {create_access_token(inactive_user.id)}"},
    ]
    for headers in bad_headers:
        _assert_rejected(client.get("/api/tasks", headers=headers))

    app.dependency_overrides[get_now] = lambda: datetime.now(UTC) + timedelta(minutes=16)
    try:
        expired = client.get("/api/tasks", headers={"Authorization": f"Bearer {valid}"})
    finally:
        app.dependency_overrides.pop(get_now, None)
    _assert_rejected(expired)


def test_health_stays_public():
    assert client.get("/api/health").status_code == 200


def test_authenticated_task_flow_over_http(auth_user):
    login = client.post(
        "/api/auth/login", json={"email": auth_user.email, "password": "tester-pass"}
    )
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    created = client.post("/api/tasks", json={"title": "secured"}, headers=headers)
    assert created.status_code == 201
    task_id = created.json()["id"]

    listed = client.get("/api/tasks", headers=headers)
    assert listed.status_code == 200
    assert task_id in {t["id"] for t in listed.json()}

    moved = client.patch(
        f"/api/tasks/{task_id}/move", json={"status": "done", "position": 1}, headers=headers
    )
    assert moved.status_code == 200
    assert moved.json()["status"] == "done"

    assert client.delete(f"/api/tasks/{task_id}", headers=headers).status_code == 204

    _assert_rejected(client.get("/api/tasks"))
