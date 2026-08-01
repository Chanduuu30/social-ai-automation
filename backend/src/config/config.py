"""
Environment-Specific Configuration Loader & Profiles.

Provides DevelopmentConfig, TestingConfig, and ProductionConfig profiles
built on top of base Pydantic Settings with dynamic environment loader.
"""

import os
from functools import lru_cache
from typing import Type

from backend.src.config.settings import Settings


class DevelopmentConfig(Settings):
    """Development environment configuration profile."""

    APP_ENV: str = "development"
    DEBUG: bool = True


class TestingConfig(Settings):
    """Automated testing environment configuration profile."""

    __test__ = False  # Prevent Pytest from treating this class as a test collection target

    APP_ENV: str = "testing"
    DEBUG: bool = True
    DB_ECHO: bool = False

    model_config = Settings.model_config.copy()
    model_config["env_file"] = ".env.test"


class ProductionConfig(Settings):
    """Production environment configuration profile with strict security defaults."""

    APP_ENV: str = "production"
    DEBUG: bool = False
    DB_ECHO: bool = False

    model_config = Settings.model_config.copy()


CONFIG_MAP: dict[str, Type[Settings]] = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


@lru_cache
def load_config() -> Settings:
    """Factory loader function that resolves configuration based on APP_ENV environment variable.

    Returns:
        Settings: An instance of the appropriate environment configuration profile.
    """
    env_name = os.getenv("APP_ENV", "development").lower()
    config_cls = CONFIG_MAP.get(env_name, DevelopmentConfig)
    return config_cls()


__all__ = [
    "DevelopmentConfig",
    "TestingConfig",
    "ProductionConfig",
    "load_config",
]
