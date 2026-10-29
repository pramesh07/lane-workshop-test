import pytest
from chpw_zm4yrk_helpers import OLD_PASSWORD, change, stored_hash

NEW_PASSWORD = "new-pass-456"


@pytest.mark.parametrize(
    "body",
    [
        {"current_password": "", "new_password": NEW_PASSWORD},
        {"new_password": NEW_PASSWORD},
        {"current_password": OLD_PASSWORD},
        {"current_password": OLD_PASSWORD, "new_password": 12345678},
        {"current_password": ["x"], "new_password": NEW_PASSWORD},
    ],
    ids=["empty-current", "missing-current", "missing-new", "non-string-new", "non-string-current"],
)
def test_malformed_body_is_rejected(signed_in, body):
    client, access, user_id, _email = signed_in
    before = stored_hash(user_id)

    resp = change(client, access, body)

    assert resp.status_code == 422
    assert isinstance(resp.json()["detail"], list)
    assert stored_hash(user_id) == before


def test_non_json_body_is_rejected(signed_in):
    client, access, user_id, _email = signed_in
    before = stored_hash(user_id)

    resp = client.post(
        "/api/auth/change-password",
        content=b"not json",
        headers={"Authorization": f"Bearer {access}", "Content-Type": "application/json"},
    )

    assert resp.status_code == 422
    assert isinstance(resp.json()["detail"], list)
    assert stored_hash(user_id) == before
