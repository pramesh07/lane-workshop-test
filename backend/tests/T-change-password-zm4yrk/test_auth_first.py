from datetime import UTC, datetime, timedelta

import pytest
from chpw_zm4yrk_helpers import OLD_PASSWORD, create_user, stored_hash
from fastapi.testclient import TestClient

from app.dependencies import get_now
from app.main import app
from app.tokens import create_access_token, create_refresh_token

URL = "/api/auth/change-password"
VALID_BODY = {"current_password": OLD_PASSWORD, "new_password": "new-pass-456"}


def _assert_unauthenticated(resp):
    assert resp.status_code == 401
    assert resp.headers["www-authenticate"] == "Bearer"


@pytest.mark.parametrize(
    "send",
    [
        lambda c: c.post(URL, json=VALID_BODY),
        lambda c: c.post(URL, json={}),
        lambda c: c.post(URL, content=b"not json", headers={"Content-Type": "application/json"}),
    ],
    ids=["valid-body", "empty-body", "non-json-body"],
)
def test_no_token_gets_401_whatever_the_body(send):
    user_id, _email = create_user()
    before = stored_hash(user_id)

    _assert_unauthenticated(send(TestClient(app)))
    assert stored_hash(user_id) == before


def test_bad_tokens_get_401():
    user_id, _email = create_user()
    inactive_id, _ = create_user("inactive", is_active=False)
    before = stored_hash(user_id)
    client = TestClient(app)

    def send(authorization, body=VALID_BODY):
        return client.post(URL, json=body, headers={"Authorization": authorization})

    _assert_unauthenticated(send("Token abc"))
    _assert_unauthenticated(send("Bearer not-a-jwt"))
    _assert_unauthenticated(send(f"Bearer {create_refresh_token(user_id)[0]}"))
    _assert_unauthenticated(send(f"Bearer {create_access_token(inactive_id)}"))
    _assert_unauthenticated(send("Bearer not-a-jwt", body={}))

    valid = create_access_token(user_id)
    app.dependency_overrides[get_now] = lambda: datetime.now(UTC) + timedelta(minutes=16)
    try:
        expired = send(f"Bearer {valid}")
    finally:
        app.dependency_overrides.pop(get_now, None)
    _assert_unauthenticated(expired)

    assert stored_hash(user_id) == before
