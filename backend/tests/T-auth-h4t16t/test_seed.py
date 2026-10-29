import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.database import SessionLocal
from app.main import app
from app.models import User
from app.security import verify_password
from app.seed import seed_default_user


@pytest.fixture
def db():
    session = SessionLocal()
    session.query(User).delete()
    session.commit()
    yield session
    session.query(User).delete()
    session.commit()
    session.close()


def test_seed_creates_single_active_user_with_hashed_password(db):
    seed_default_user(db, "  Admin@Example.com ", "s3cret-pass")

    users = db.query(User).all()
    assert len(users) == 1
    user = users[0]
    assert user.email == "admin@example.com"
    assert user.is_active is True
    assert user.password_hash != "s3cret-pass"
    assert verify_password("s3cret-pass", user.password_hash)
    assert not verify_password("wrong", user.password_hash)


def test_seed_is_idempotent_and_keeps_existing_password(db):
    seed_default_user(db, "admin@example.com", "s3cret-pass")
    original_hash = db.query(User).one().password_hash

    seed_default_user(db, "ADMIN@example.com", "different-pass")

    users = db.query(User).all()
    assert len(users) == 1
    assert users[0].password_hash == original_hash


@pytest.mark.parametrize(
    ("email", "password"),
    [("", "s3cret-pass"), ("admin@example.com", ""), ("   ", "s3cret-pass")],
)
def test_seed_skips_when_config_missing(db, email, password):
    seed_default_user(db, email, password)

    assert db.query(User).count() == 0


def test_app_startup_seeds_default_user(db, monkeypatch):
    monkeypatch.setattr(settings, "seed_user_email", "startup@example.com")
    monkeypatch.setattr(settings, "seed_user_password", "startup-pass")

    with TestClient(app):
        pass

    user = db.query(User).one()
    assert user.email == "startup@example.com"
    assert verify_password("startup-pass", user.password_hash)
