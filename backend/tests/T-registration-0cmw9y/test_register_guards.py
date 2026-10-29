import pytest
from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import User

EMAIL_PREFIX = "reg-0cmw9y-"


def _user_count():
    db = SessionLocal()
    try:
        return db.query(User).count()
    finally:
        db.close()


MALFORMED_BODIES = {
    "missing email": {"json": {"password": "s3cret-pass"}},
    "missing password": {"json": {"email": f"{EMAIL_PREFIX}m@example.com"}},
    "non-string email": {"json": {"email": 1, "password": "s3cret-pass"}},
    "non-string password": {"json": {"email": f"{EMAIL_PREFIX}m@example.com", "password": 12345678}},
    "non-JSON body": {"content": b"email=x&password=y", "headers": {"Content-Type": "text/plain"}},
}


@pytest.mark.parametrize("request_kwargs", MALFORMED_BODIES.values(), ids=MALFORMED_BODIES.keys())
def test_malformed_body_is_422(request_kwargs):
    before = _user_count()

    resp = TestClient(app).post("/api/auth/register", **request_kwargs)

    assert resp.status_code == 422
    assert _user_count() == before

