"""
Loguru Structured Logging Engine with Configuration Binding.

Configures non-blocking, multi-sink JSON & formatted logging for stdout,
application log files, and error log files based on application configuration.
"""

import sys
from pathlib import Path
from loguru import logger

from backend.src.config.settings import Settings, get_settings

LOG_DIR = Path(__file__).resolve().parent.parent.parent.parent / "logs"


def setup_logging(settings: Settings | None = None) -> None:
    """Configures Loguru logger sinks using active application settings.

    Args:
        settings: Settings instance. If None, loaded via get_settings().
    """
    if settings is None:
        settings = get_settings()

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_level = "DEBUG" if settings.DEBUG else "INFO"

    # Reset existing handlers to prevent duplicate logs
    logger.remove()

    # Terminal stdout logging sink
    logger.add(
        sys.stdout,
        level=log_level,
        colorize=True,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
            "<level>{message}</level>"
        ),
        enqueue=True,
    )

    # Standard application output log sink (Daily rotated, 10MB limit)
    logger.add(
        LOG_DIR / "app.log",
        rotation="10 MB",
        retention="14 days",
        compression="zip",
        level="INFO",
        format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name}:{function}:{line} - {message}",
        enqueue=True,
    )

    # Error log sink (Rotation 5MB, retention 30 days)
    logger.add(
        LOG_DIR / "error.log",
        rotation="5 MB",
        retention="30 days",
        compression="zip",
        level="ERROR",
        format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name}:{function}:{line} - {message}",
        enqueue=True,
    )

    logger.info(
        f"Logging system initialized for [{settings.APP_NAME}] in [{settings.APP_ENV.upper()}] environment."
    )


__all__ = ["logger", "setup_logging"]
