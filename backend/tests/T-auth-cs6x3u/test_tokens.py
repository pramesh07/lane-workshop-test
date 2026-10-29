import uuid
from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app import tokens
from app.config import settings

NOW = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
USER_ID = uuid.uuid4()


@pytest.fixture(autouse=True)
def secret(monkeypatch):
    monkeypatch.setattr(settings, "jwt_secret", "unit-secret-" + "y" * 32)


def test_access_token_claims_and_rejections(monkeypatch):
    token = tokens.create_access_token(USER_ID, now=NOW)

    claims = tokens.decode_token(token, tokens.ACCESS, now=NOW)
    assert claims["sub"] == str(USER_ID)
    assert claims["type"] == "access"
    assert claims["exp"] == int((NOW + timedelta(minutes=15)).timestamp())

    with pytest.raises(tokens.InvalidToken):
        tokens.decode_token(token, tokens.ACCESS, now=NOW + timedelta(minutes=16))

    forged = jwt.encode(
        {"sub": str(USER_ID), "type": "access", "exp": NOW + timedelta(minutes=15)},
        "some-other-secret-" + "z" * 32,
        algorithm="HS256",
    )
    with pytest.raises(tokens.InvalidToken):
        tokens.decode_token(forged, tokens.ACCESS, now=NOW)

    refresh, _jti, _exp = tokens.create_refresh_token(USER_ID, now=NOW)
    with pytest.raises(tokens.InvalidToken):
        tokens.decode_token(refresh, tokens.ACCESS, now=NOW)

    with pytest.raises(tokens.InvalidToken):
        tokens.decode_token("not-a-jwt", tokens.ACCESS, now=NOW)

    monkeypatch.setattr(settings, "jwt_secret", "")
    with pytest.raises(RuntimeError):
        tokens.create_access_token(USER_ID, now=NOW)
