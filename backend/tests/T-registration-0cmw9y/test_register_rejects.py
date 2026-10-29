import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func

from app import crud
from app.config import settings
from app.database import SessionLocal
from app.main import app
from app.models import User
from app.security import hash_password

EMAIL_PREFIX = "reg-0cmw9y-"
EXISTING_EMAIL = f"{EMAIL_PREFIX}dup@example.com"
DUPLICATE_DETAIL = "An account with this email already exists"


def _cleanup():
    db = SessionLocal()
    try:
        db.query(User).filter(User.email.ilike(f"%{EMAIL_PREFIX}%")).delete(
            synchronize_session=False
        )
        db.commit()
    finally:
        db.close()


@pytest.fixture(autouse=True)
def clean_users(monkeypatch):
    monkeypatch.setattr(settings, "jwt_secret", "test-secret-" + "x" * 32)
    _cleanup()
    yield
    _cleanup()


def _register(email, password="s3cret-pass"):
    return TestClient(app).post("/api/auth/register", json={"email": email, "password": password})


def _users_with_email(email):
    db = SessionLocal()
    try:
        return db.query(User).filter(func.lower(User.email) == email.lower()).all()
    finally:
        db.close()


@pytest.mark.parametrize("is_active", [True, False])
def test_duplicate_email_ignoring_case_and_padding_is_409(is_active):
    db = SessionLocal()
    try:
        existing = User(
            email=EXISTING_EMAIL, password_hash=hash_password("original-pass"), is_active=is_active
        )
        db.add(existing)
        db.commit()
        original_hash = existing.password_hash
    finally:
        db.close()

    resp = _register("  Reg-0cmw9y-Dup@Example.COM  ", password="another-pass")

    assert resp.status_code == 409
    assert resp.json() == {"detail": DUPLICATE_DETAIL}
    users = _users_with_email(EXISTING_EMAIL)
    assert len(users) == 1
    assert users[0].password_hash == original_hash


def _user_count():
    db = SessionLocal()
    try:
        return db.query(User).count()
    finally:
        db.close()


INVALID_EMAILS = {
    "empty": "",
    "no @": f"{EMAIL_PREFIX}example.com",
    "two @": f"{EMAIL_PREFIX}a@b@example.com",
    "empty local part": "@example.com",
    "domain without a dot": f"{EMAIL_PREFIX}a@example",
    "domain ends with a dot": f"{EMAIL_PREFIX}a@b.",
    "domain starts with a dot": f"{EMAIL_PREFIX}a@.b",
    "inner whitespace": f"{EMAIL_PREFIX}a b@example.com",
    "321 characters": f"{EMAIL_PREFIX}{'a' * (321 - len(EMAIL_PREFIX) - len('@example.com'))}@example.com",
}


@pytest.mark.parametrize("email", INVALID_EMAILS.values(), ids=INVALID_EMAILS.keys())
def test_invalid_email_is_422_and_writes_nothing(email):
    before = _user_count()

    resp = _register(email)

    assert resp.status_code == 422
    assert _user_count() == before


REJECTED_PASSWORDS = {
    "7 characters": "a" * 7,
    "73 bytes": "a" * 73,
    "25 multi-byte characters, 75 bytes": "€" * 25,
}
ACCEPTED_PASSWORDS = {
    "8 characters": "a" * 8,
    "exactly 72 bytes": "a" * 72,
}


@pytest.mark.parametrize("password", REJECTED_PASSWORDS.values(), ids=REJECTED_PASSWORDS.keys())
def test_password_outside_limits_is_422_and_writes_nothing(password):
    before = _user_count()

    resp = _register(f"{EMAIL_PREFIX}pw@example.com", password=password)

    assert resp.status_code == 422
    assert _user_count() == before


@pytest.mark.parametrize("password", ACCEPTED_PASSWORDS.values(), ids=ACCEPTED_PASSWORDS.keys())
def test_password_at_limits_is_accepted(password):
    assert _register(f"{EMAIL_PREFIX}pw@example.com", password=password).status_code == 201


def test_duplicate_that_slips_past_the_check_is_409_not_500(monkeypatch):
    email = f"{EMAIL_PREFIX}race@example.com"
    db = SessionLocal()
    try:
        db.add(User(email=email, password_hash=hash_password("winner-pass")))
        db.commit()
    finally:
        db.close()
    # As if a concurrent registration committed between the existence check and the write.
    monkeypatch.setattr(crud, "get_user_by_email", lambda db, email: None)

    resp = _register(email, password="loser-pass")

    assert resp.status_code == 409
    assert resp.json() == {"detail": DUPLICATE_DETAIL}
    assert len(_users_with_email(email)) == 1
