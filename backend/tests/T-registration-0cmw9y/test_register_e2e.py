import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.database import SessionLocal
from app.main import app
from app.models import User

EMAIL_PREFIX = "reg-0cmw9y-"


@pytest.fixture(autouse=True)
def clean_users(monkeypatch):
    monkeypatch.setattr(settings, "jwt_secret", "test-secret-" + "x" * 32)

    def cleanup():
        db = SessionLocal()
        try:
            db.query(User).filter(User.email.ilike(f"%{EMAIL_PREFIX}%")).delete(
                synchronize_session=False
            )
            db.commit()
        finally:
            db.close()

    cleanup()
    yield
    cleanup()


def test_e2e_duplicate_keeps_the_first_account():
    client = TestClient(app)
    email = f"{EMAIL_PREFIX}e2e@example.com"

    first = client.post("/api/auth/register", json={"email": email, "password": "first-pass"})
    again = client.post(
        "/api/auth/register", json={"email": f"  {email.upper()} ", "password": "second-pass"}
    )
    login = client.post("/api/auth/login", json={"email": email, "password": "first-pass"})

    assert first.status_code == 201
    assert again.status_code == 409
    assert login.status_code == 200
