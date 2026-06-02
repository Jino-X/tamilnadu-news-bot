import sys
from pathlib import Path

from loguru import logger

from app.config import settings


def setup_logger() -> None:
    logger.remove()

    log_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )

    json_format = (
        '{{"time": "{time:YYYY-MM-DDTHH:mm:ss.SSSZ}", '
        '"level": "{level}", '
        '"name": "{name}", '
        '"function": "{function}", '
        '"line": "{line}", '
        '"message": "{message}"}}'
    )

    if settings.is_production:
        logger.add(
            sys.stdout,
            format=json_format,
            level="INFO",
            serialize=True,
        )
    else:
        logger.add(
            sys.stdout,
            format=log_format,
            level="DEBUG",
            colorize=True,
        )

    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    logger.add(
        log_dir / "app.log",
        format=log_format if settings.is_development else json_format,
        level="DEBUG" if settings.is_development else "INFO",
        rotation="10 MB",
        retention="7 days",
        compression="zip",
        serialize=settings.is_production,
    )

    logger.add(
        log_dir / "error.log",
        format=log_format if settings.is_development else json_format,
        level="ERROR",
        rotation="10 MB",
        retention="30 days",
        compression="zip",
        serialize=settings.is_production,
    )


def get_logger(name: str = __name__):
    return logger.bind(name=name)
