from chpw_zm4yrk_helpers import OLD_PASSWORD, change, login, stored_hash
from fastapi.testclient import TestClient

from app.main import app


def test_new_password_equal_to_current_is_rejected(signed_in):
    client, access, user_id, _email = signed_in
    before = stored_hash(user_id)

    resp = change(client, access, {"current_password": OLD_PASSWORD, "new_password": OLD_PASSWORD})

    assert resp.status_code == 422
    assert stored_hash(user_id) == before


def test_new_password_differing_only_in_case_is_accepted(signed_in):
    client, access, _user_id, email = signed_in
    upper = OLD_PASSWORD.upper()

    resp = change(client, access, {"current_password": OLD_PASSWORD, "new_password": upper})

    assert resp.status_code == 200
    assert login(TestClient(app), email, upper).status_code == 200
