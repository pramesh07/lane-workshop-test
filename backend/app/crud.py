import uuid
from datetime import datetime

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import RefreshToken, Task, TaskStatus, User
from app.schemas import TaskCreate, TaskMove, TaskUpdate


def get_tasks(db: Session, q: str | None = None) -> list[Task]:
    stmt = select(Task).order_by(Task.status, Task.position)
    term = (q or "").strip()
    if term:
        escaped = term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        pattern = f"%{escaped}%"
        stmt = stmt.where(
            or_(
                Task.title.ilike(pattern, escape="\\"),
                Task.description.ilike(pattern, escape="\\"),
            )
        )
    return list(db.execute(stmt).scalars().all())


def get_task(db: Session, task_id: uuid.UUID) -> Task | None:
    return db.get(Task, task_id)


def _next_position(db: Session, status: TaskStatus) -> float:
    max_position = db.execute(
        select(func.max(Task.position)).where(Task.status == status)
    ).scalar()
    return (max_position or 0) + 1


def create_task(db: Session, task_in: TaskCreate) -> Task:
    task = Task(
        title=task_in.title,
        description=task_in.description,
        status=task_in.status,
        position=_next_position(db, task_in.status),
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def update_task(db: Session, task: Task, task_in: TaskUpdate) -> Task:
    data = task_in.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


def move_task(db: Session, task: Task, move_in: TaskMove) -> Task:
    task.status = move_in.status
    task.position = move_in.position
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task) -> None:
    db.delete(task)
    db.commit()


class EmailAlreadyRegistered(Exception):
    """A user with this email already exists (e.g. a concurrent registration won the race)."""


def create_user(db: Session, email: str, password_hash: str) -> User:
    user = User(email=email, password_hash=password_hash)
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise EmailAlreadyRegistered(email) from exc
    db.refresh(user)
    return user


def get_user(db: Session, user_id: uuid.UUID | str) -> User | None:
    return db.get(User, uuid.UUID(str(user_id)))


def get_user_by_email(db: Session, email: str) -> User | None:
    stmt = select(User).where(func.lower(User.email) == email.lower())
    return db.execute(stmt).scalar_one_or_none()


def create_refresh_token(
    db: Session, jti: str, user_id: uuid.UUID, expires_at: datetime
) -> RefreshToken:
    token = RefreshToken(jti=jti, user_id=user_id, expires_at=expires_at)
    db.add(token)
    db.commit()
    return token


def get_refresh_token(db: Session, jti: str) -> RefreshToken | None:
    return db.get(RefreshToken, jti)


def rotate_refresh_token(
    db: Session, old: RefreshToken, new_jti: str, expires_at: datetime, now: datetime
) -> RefreshToken:
    """Revoke `old` and record its replacement in a single commit."""
    old.revoked_at = now
    new = RefreshToken(jti=new_jti, user_id=old.user_id, expires_at=expires_at)
    db.add(new)
    db.commit()
    return new


def revoke_refresh_token(db: Session, token: RefreshToken, now: datetime) -> None:
    token.revoked_at = now
    db.commit()


def change_password(
    db: Session,
    user: User,
    password_hash: str,
    new_jti: str,
    expires_at: datetime,
    now: datetime,
) -> RefreshToken:
    """Set the new hash, revoke every live refresh token of the user and record the new
    one — in a single commit, so a failure leaves the password and sessions unchanged."""
    try:
        user.password_hash = password_hash
        db.query(RefreshToken).filter(
            RefreshToken.user_id == user.id, RefreshToken.revoked_at.is_(None)
        ).update({RefreshToken.revoked_at: now}, synchronize_session=False)
        token = RefreshToken(jti=new_jti, user_id=user.id, expires_at=expires_at)
        db.add(token)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return token
