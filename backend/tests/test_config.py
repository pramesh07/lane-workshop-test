from app.config import settings


def test_settings_load_with_defaults():
    assert settings.database_url.startswith("postgresql")
    assert isinstance(settings.cors_origins_list, list)
    assert len(settings.cors_origins_list) > 0
