import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.models import TaskStatus


class TaskBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None


class TaskCreate(TaskBase):
    status: TaskStatus = TaskStatus.TODO


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    status: TaskStatus | None = None
    position: float | None = None


class TaskMove(BaseModel):
    status: TaskStatus
    position: float


class TaskOut(TaskBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    status: TaskStatus
    position: float
    created_at: datetime
    updated_at: datetime


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str


class LoginIn(BaseModel):
    email: str = Field(min_length=1, max_length=320)
    password: str = Field(min_length=1)


EMAIL_MAX_LENGTH = 320  # users.email column limit
PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_BYTES = 72  # bcrypt's input limit


def normalise_email(value: str) -> str:
    """Trim and lower-case an email, then check it is shaped like local@domain.tld."""
    email = value.strip().lower()
    if not 1 <= len(email) <= EMAIL_MAX_LENGTH:
        raise ValueError(f"email must be 1-{EMAIL_MAX_LENGTH} characters")
    if any(ch.isspace() for ch in email):
        raise ValueError("email must not contain whitespace")
    local, at, domain = email.partition("@")
    if not at or "@" in domain:
        raise ValueError("email must contain exactly one @")
    labels = domain.split(".")
    if not local or len(labels) < 2 or not all(labels):
        raise ValueError("email must look like name@domain.tld")
    return email


def check_password_length(value: str) -> str:
    """Enforce the password length rule shared by registration and password change."""
    # bcrypt ignores input past 72 bytes, so a longer password could never log in
    if len(value) < PASSWORD_MIN_LENGTH or len(value.encode()) > PASSWORD_MAX_BYTES:
        raise ValueError(
            f"password must be at least {PASSWORD_MIN_LENGTH} characters "
            f"and at most {PASSWORD_MAX_BYTES} bytes"
        )
    return value


class RegisterIn(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def _normalise_email(cls, value: str) -> str:
        return normalise_email(value)

    @field_validator("password")
    @classmethod
    def _check_password_length(cls, value: str) -> str:
        return check_password_length(value)


class ChangePasswordIn(BaseModel):
    current_password: str = Field(min_length=1)
    new_password: str

    @field_validator("new_password")
    @classmethod
    def _check_new_password_length(cls, value: str) -> str:
        return check_password_length(value)

    @model_validator(mode="after")
    def _check_new_password_differs(self) -> "ChangePasswordIn":
        if self.new_password == self.current_password:
            raise ValueError("new password must differ from the current password")
        return self


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
