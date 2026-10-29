import pytest
from chpw_zm4yrk_helpers import EMAIL_PREFIX, OLD_PASSWORD, stored_hash
from fastapi.testclient import TestClient

from app.main import app

URL = "/api/auth/change-password"
JSON = {"Content-Type": "application/json"}


def _type_and_loc(resp):
    return [(err["type"], err["loc"]) for err in resp.json()["detail"]]


@pytest.mark.parametrize(
    ("content", "headers"),
    [
        (b'{"current_password": }', JSON),
        (b"", JSON),
        (b"[1, 2]", JSON),
        (b'"a string"', JSON),
        (
            b'{"current_password": "old-pass-123", "new_password": "new-pass-456"}',
            {"Content-Type": "text/plain"},
        ),
    ],
    ids=["invalid-json", "empty-body", "json-list", "json-string", "text-plain"],
)
def test_malformed_body_matches_the_standard_422(signed_in, content, headers):
    client, access, user_id, _email = signed_in
    before = stored_hash(user_id)

    resp = client.post(
        URL, content=content, headers={**headers, "Authorization": f"Bearer {access}"}
    )
    standard = TestClient(app).post("/api/auth/register", content=content, headers=headers)

    assert standard.status_code == 422
    assert resp.status_code == 422
    assert _type_and_loc(resp) == _type_and_loc(standard)
    assert stored_hash(user_id) == before


def test_deeply_nested_json_is_a_422_not_a_500(signed_in):
    client, access, user_id, _email = signed_in
    before = stored_hash(user_id)
    nested = b"[" * 100_000 + b"]" * 100_000

    resp = client.post(URL, content=nested, headers={**JSON, "Authorization": f"Bearer {access}"})

    assert resp.status_code == 422
    assert stored_hash(user_id) == before


def test_unknown_extra_fields_are_ignored(signed_in):
    client, access, _user_id, _email = signed_in

    resp = client.post(
        URL,
        json={
            "current_password": OLD_PASSWORD,
            "new_password": "new-pass-456",
            "email": f"{EMAIL_PREFIX}other@example.com",
            "user_id": "someone-else",
        },
        headers={"Authorization": f"Bearer {access}"},
    )

    assert resp.status_code == 200


def test_no_token_gets_the_standard_401_body():
    resp = TestClient(app).post(URL, content=b"not json", headers=JSON)

    assert resp.status_code == 401
    assert resp.json() == {"detail": "Not authenticated"}


def test_openapi_documents_the_body_and_the_422():
    operation = TestClient(app).get("/openapi.json").json()["paths"][URL]["post"]

    schema = operation["requestBody"]["content"]["application/json"]["schema"]
    assert set(schema["required"]) == {"current_password", "new_password"}
    assert "422" in operation["responses"]
