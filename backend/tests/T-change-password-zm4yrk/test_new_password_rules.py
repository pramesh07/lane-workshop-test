import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas import check_password_length

from chpw_zm4yrk_helpers import EMAIL_PREFIX, OLD_PASSWORD, change, stored_hash

EIGHT = "a" * 8
SEVEN = "a" * 7
BYTES_72 = "a" * 72
BYTES_73 = "a" * 73
MULTIBYTE_75 = "€" * 25  # 25 characters, 75 UTF-8 bytes


@pytest.mark.parametrize("password", [SEVEN, BYTES_73, MULTIBYTE_75, ""])
def test_shared_check_rejects(password):
    with pytest.raises(ValueError):
        check_password_length(password)


@pytest.mark.parametrize("password", [EIGHT, BYTES_72, "€" * 24])
def test_shared_check_accepts(password):
    assert check_password_length(password) == password


@pytest.mark.parametrize("new_password", [SEVEN, BYTES_73, MULTIBYTE_75])
def test_change_rejects_new_password_outside_the_limits(signed_in, new_password):
    client, access, user_id, _email = signed_in
    before = stored_hash(user_id)

    resp = change(client, access, {"current_password": OLD_PASSWORD, "new_password": new_password})

    assert resp.status_code == 422
    assert stored_hash(user_id) == before


@pytest.mark.parametrize("new_password", [EIGHT, BYTES_72])
def test_change_accepts_new_password_at_the_limits(signed_in, new_password):
    client, access, _user_id, _email = signed_in

    resp = change(client, access, {"current_password": OLD_PASSWORD, "new_password": new_password})

    assert resp.status_code == 200


@pytest.mark.parametrize("password", [SEVEN, BYTES_73, MULTIBYTE_75])
def test_registration_limits_are_unchanged(password):
    resp = TestClient(app).post(
        "/api/auth/register",
        json={"email": f"{EMAIL_PREFIX}reg@example.com", "password": password},
    )

    assert resp.status_code == 422
