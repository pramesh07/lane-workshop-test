import email.message
import json
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app import crud, tokens
from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user, get_now
from app.models import RefreshToken, User
from app.schemas import ChangePasswordIn, LoginIn, RegisterIn, TokenOut, UserOut
from app.security import hash_password, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])

REFRESH_COOKIE = "refresh_token"
REFRESH_COOKIE_PATH = "/api/auth"
DUPLICATE_EMAIL_DETAIL = "An account with this email already exists"
WRONG_CURRENT_PASSWORD_DETAIL = "Current password is incorrect"


def _issue_tokens(
    db: Session,
    response: Response,
    user: User,
    replacing: RefreshToken | None = None,
    now: datetime | None = None,
) -> TokenOut:
    refresh_token, jti, expires_at = tokens.create_refresh_token(user.id, now=now)
    if replacing is None:
        crud.create_refresh_token(db, jti, user.id, expires_at)
    else:
        crud.rotate_refresh_token(db, replacing, jti, expires_at, now or tokens.utcnow())
    return _token_response(response, user, refresh_token, now)


def _token_response(
    response: Response, user: User, refresh_token: str, now: datetime | None = None
) -> TokenOut:
    response.set_cookie(
        REFRESH_COOKIE,
        refresh_token,
        max_age=settings.refresh_token_expire_days * 24 * 60 * 60,
        path=REFRESH_COOKIE_PATH,
        httponly=True,
        samesite="lax",
        secure=settings.refresh_cookie_secure,
    )
    return TokenOut(
        access_token=tokens.create_access_token(user.id, now=now),
        expires_in=settings.access_token_expire_minutes * 60,
    )


def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(
        REFRESH_COOKIE,
        path=REFRESH_COOKIE_PATH,
        httponly=True,
        samesite="lax",
        secure=settings.refresh_cookie_secure,
    )


def _reject_refresh() -> JSONResponse:
    response = JSONResponse(status_code=401, content={"detail": "Invalid refresh token"})
    _clear_refresh_cookie(response)
    return response


@router.post("/login", response_model=TokenOut)
def login(credentials: LoginIn, response: Response, db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, credentials.email.strip())
    if (
        user is None
        or not user.is_active
        or not verify_password(credentials.password, user.password_hash)
    ):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return _issue_tokens(db, response, user)


@router.post("/register", response_model=TokenOut, status_code=201)
def register(details: RegisterIn, response: Response, db: Session = Depends(get_db)):
    email = details.email  # normalised by RegisterIn
    if crud.get_user_by_email(db, email) is not None:
        raise HTTPException(status_code=409, detail=DUPLICATE_EMAIL_DETAIL)
    try:
        user = crud.create_user(db, email, hash_password(details.password))
    except crud.EmailAlreadyRegistered:
        raise HTTPException(status_code=409, detail=DUPLICATE_EMAIL_DETAIL) from None
    return _issue_tokens(db, response, user)


@router.post("/refresh", response_model=TokenOut)
def refresh(
    response: Response,
    refresh_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
    now: datetime = Depends(get_now),
):
    try:
        claims = tokens.decode_token(refresh_token or "", tokens.REFRESH, now=now)
        user = crud.get_user(db, claims["sub"])
    except (tokens.InvalidToken, KeyError, ValueError):
        return _reject_refresh()
    stored = crud.get_refresh_token(db, claims.get("jti", ""))
    if (
        stored is None
        or stored.revoked_at is not None
        or user is None
        or not user.is_active
        or stored.user_id != user.id
    ):
        return _reject_refresh()
    return _issue_tokens(db, response, user, replacing=stored, now=now)


@router.post("/logout", status_code=204)
def logout(
    refresh_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
    now: datetime = Depends(get_now),
):
    try:
        claims = tokens.decode_token(refresh_token or "", tokens.REFRESH, now=now)
    except tokens.InvalidToken:
        claims = {}
    stored = crud.get_refresh_token(db, claims["jti"]) if "jti" in claims else None
    if stored is not None and stored.revoked_at is None:
        crud.revoke_refresh_token(db, stored, now)
    response = Response(status_code=204)
    _clear_refresh_cookie(response)
    return response


def _is_json(content_type: str | None) -> bool:
    if not content_type:
        return True
    message = email.message.Message()
    message["content-type"] = content_type
    subtype = message.get_content_subtype()
    return message.get_content_maintype() == "application" and (
        subtype == "json" or subtype.endswith("+json")
    )


def _json_invalid(loc: tuple, ctx: dict | None = None, body: Any = None) -> RequestValidationError:
    error = {"type": "json_invalid", "loc": loc, "msg": "JSON decode error", "input": {}}
    if ctx is not None:
        error["ctx"] = ctx
    return RequestValidationError([error], body=body)


async def _change_password_body(
    request: Request, _user: User = Depends(get_current_user)
) -> ChangePasswordIn:
    """Read the body only once the access token is accepted, so auth failures are 401, not 422.

    Mirrors the framework's own JSON-body handling so the 422s keep the standard shape.
    """
    body: Any = None
    body_bytes = await request.body()
    if body_bytes:
        body = body_bytes
        if _is_json(request.headers.get("content-type")):
            try:
                body = json.loads(body_bytes)
            except json.JSONDecodeError as exc:
                raise _json_invalid(("body", exc.pos), {"error": exc.msg}, exc.doc) from None
            except (ValueError, RecursionError):  # undecodable bytes, or nested too deep to parse
                raise _json_invalid(("body",)) from None
    if body is None:
        raise RequestValidationError(
            [{"type": "missing", "loc": ("body",), "msg": "Field required", "input": None}]
        )
    try:
        return ChangePasswordIn.model_validate(body, from_attributes=True)
    except ValidationError as exc:
        errors = [{**err, "loc": ("body", *err["loc"])} for err in exc.errors(include_url=False)]
        raise RequestValidationError(errors, body=body) from None


@router.post(
    "/change-password",
    response_model=TokenOut,
    responses={
        422: {
            "description": "Validation Error",
            "content": {
                "application/json": {"schema": {"$ref": "#/components/schemas/HTTPValidationError"}}
            },
        }
    },
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {"application/json": {"schema": ChangePasswordIn.model_json_schema()}},
        }
    },
)
def change_password(
    response: Response,
    details: ChangePasswordIn = Depends(_change_password_body),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    now: datetime = Depends(get_now),
):
    if not verify_password(details.current_password, user.password_hash):
        raise HTTPException(status_code=400, detail=WRONG_CURRENT_PASSWORD_DETAIL)
    refresh_token, jti, expires_at = tokens.create_refresh_token(user.id, now=now)
    crud.change_password(db, user, hash_password(details.new_password), jti, expires_at, now)
    return _token_response(response, user, refresh_token, now)


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
