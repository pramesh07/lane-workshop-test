from fastapi.testclient import TestClient

from app.main import app

from chpw_zm4yrk_helpers import OLD_PASSWORD, change, login


def test_e2e_rejected_changes_keep_the_account_and_session(signed_in):
    client, access, _user_id, email = signed_in

    wrong = change(client, access, {"current_password": "not-it-123", "new_password": "new-pass-456"})
    short = change(client, access, {"current_password": OLD_PASSWORD, "new_password": "short77"})

    assert wrong.status_code == 400
    assert short.status_code == 422
    assert login(TestClient(app), email, OLD_PASSWORD).status_code == 200
    assert client.post("/api/auth/refresh").status_code == 200
