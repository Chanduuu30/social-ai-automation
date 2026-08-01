"""
Unit Tests for Module 2: Configuration System.

Tests settings schemas, environment profile loading (Dev, Test, Prod),
dynamic connection string calculation, secret protection, and logging bindings.
"""

import os
import pytest
from pydantic import SecretStr

from backend.src.config.settings import (
    Settings,
    DatabaseSettings,
    RedisSettings,
    get_settings,
)
from backend.src.config.config import (
    DevelopmentConfig,
    TestingConfig,
    ProductionConfig,
    load_config,
)
from backend.src.core.logging import setup_logging


def test_default_settings_instantiation() -> None:
    """Verifies default Settings class loads valid baseline values."""
    settings = Settings()
    assert settings.APP_NAME == "Social AI Automation Platform"
    assert settings.API_V1_STR == "/api/v1"
    assert settings.ai.OLLAMA_MODEL == "gemma3"
    assert settings.search.SEARCH_MAX_RESULTS == 10


def test_database_url_assembly() -> None:
    """Verifies PostgreSQL AsyncPG URL assembly from individual credentials."""
    db_settings = DatabaseSettings(
        POSTGRES_SERVER="db.example.com",
        POSTGRES_PORT=5432,
        POSTGRES_USER="test_user",
        POSTGRES_PASSWORD=SecretStr("secret_pass"),
        POSTGRES_DB="test_db",
    )
    assert db_settings.DATABASE_URL == "postgresql+asyncpg://test_user:secret_pass@db.example.com:5432/test_db"


def test_redis_url_assembly() -> None:
    """Verifies Redis URL assembly with and without password authentication."""
    redis_no_pass = RedisSettings(REDIS_HOST="127.0.0.1", REDIS_PORT=6379, REDIS_DB=2)
    assert redis_no_pass.REDIS_URL == "redis://127.0.0.1:6379/2"

    redis_with_pass = RedisSettings(
        REDIS_HOST="127.0.0.1",
        REDIS_PORT=6379,
        REDIS_DB=2,
        REDIS_PASSWORD=SecretStr("redis_pass"),
    )
    assert redis_with_pass.REDIS_URL == "redis://:redis_pass@127.0.0.1:6379/2"


def test_environment_profile_loader(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verifies dynamic config resolution via load_config based on APP_ENV."""
    # Test Development resolution
    monkeypatch.setenv("APP_ENV", "development")
    load_config.cache_clear()
    dev_cfg = load_config()
    assert isinstance(dev_cfg, DevelopmentConfig)
    assert dev_cfg.DEBUG is True

    # Test Testing resolution
    monkeypatch.setenv("APP_ENV", "testing")
    load_config.cache_clear()
    test_cfg = load_config()
    assert isinstance(test_cfg, TestingConfig)
    assert test_cfg.APP_ENV == "testing"

    # Test Production resolution
    monkeypatch.setenv("APP_ENV", "production")
    load_config.cache_clear()
    prod_cfg = load_config()
    assert isinstance(prod_cfg, ProductionConfig)
    assert prod_cfg.DEBUG is False


def test_secret_masking() -> None:
    """Verifies Pydantic SecretStr prevents plain-text secret exposure in repr/str."""
    db_settings = DatabaseSettings(POSTGRES_PASSWORD=SecretStr("super_secret_password"))
    raw_repr = repr(db_settings.POSTGRES_PASSWORD)
    assert "super_secret_password" not in raw_repr
    assert db_settings.POSTGRES_PASSWORD.get_secret_value() == "super_secret_password"


def test_logging_initialization_with_settings() -> None:
    """Verifies setup_logging integrates cleanly with settings instance."""
    settings = Settings()
    setup_logging(settings)
