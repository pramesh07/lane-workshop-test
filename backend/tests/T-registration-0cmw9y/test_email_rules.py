import pytest

INVALID = [
    "",
    "a.example.com",
    "a@b@example.com",
    "@example.com",
    "a@example",
    "a@b.",
    "a@.b",
    "a b@example.com",
    "a" * (321 - len("@example.com")) + "@example.com",
]


def test_normalise_email_accepts_a_plain_address():
    from app.schemas import normalise_email

    assert normalise_email("a@b.co") == "a@b.co"


def test_normalise_email_trims_and_lower_cases():
    from app.schemas import normalise_email

    assert normalise_email(" Alice@Example.COM ") == "alice@example.com"


@pytest.mark.parametrize("value", INVALID)
def test_normalise_email_rejects(value):
    from app.schemas import normalise_email

    with pytest.raises(ValueError):
        normalise_email(value)
