"""Application-wide logging configuration.

Uses the standard library ``logging`` module with a single, consistent
formatter so logs are readable both in a local terminal and when captured by
a process manager or container runtime.
"""

from __future__ import annotations

import logging
import sys

from app.config import get_settings

_CONFIGURED = False


def configure_logging() -> None:
    """Configure root logging handlers exactly once per process."""
    global _CONFIGURED
    if _CONFIGURED:
        return

    settings = get_settings()

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    handler = logging.StreamHandler(stream=sys.stdout)
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(settings.log_level)
    root_logger.handlers.clear()
    root_logger.addHandler(handler)

    # Quiet down noisy third-party loggers unless we're debugging.
    if settings.log_level != "DEBUG":
        logging.getLogger("httpx").setLevel(logging.WARNING)
        logging.getLogger("httpcore").setLevel(logging.WARNING)
        logging.getLogger("openai").setLevel(logging.WARNING)
        logging.getLogger("uvicorn.access").setLevel(logging.WARNING)

    _CONFIGURED = True


def get_logger(name: str) -> logging.Logger:
    """Return a module-level logger, ensuring logging is configured first."""
    configure_logging()
    return logging.getLogger(name)
