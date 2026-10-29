from app.database import SessionLocal
from app.models import User
from app.security import hash_password

EMAIL_PREFIX = "chpw-zm4yrk-"
OLD_PASSWORD = "old-pass-123"


def create_user(name="a", password=OLD_PASSWORD, is_active=True):
    db = SessionLocal()
    try:
        user = User(
            email=f"{EMAIL_PREFIX}{name}@example.com",
            password_hash=hash_password(password),
            is_active=is_active,
        )
        db.add(user)
        db.commit()
        return user.id, user.email
    finally:
        db.close()


def stored_hash(user_id):
    db = SessionLocal()
    try:
        return db.get(User, user_id).password_hash
    finally:
        db.close()


def login(client, email, password=OLD_PASSWORD):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def change(client, access_token, body):
    return client.post(
        "/api/auth/change-password",
        json=body,
        headers={"Authorization": f"Bearer {access_token}"},
    )
