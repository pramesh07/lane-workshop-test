import logging

from sqlalchemy.orm import Session

from app import crud
from app.security import hash_password

logger = logging.getLogger(__name__)


def seed_default_user(db: Session, email: str, password: str) -> None:
    email = email.strip().lower()
    if not email or not password:
        logger.warning("SEED_USER_EMAIL or SEED_USER_PASSWORD not set; skipping user seed")
        return
    if crud.get_user_by_email(db, email) is not None:
        return
    crud.create_user(db, email, hash_password(password))
