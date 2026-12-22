"""Centralized logging configuration that avoids logging sensitive document contents."""

from __future__ import annotations

import logging
import sys

from config.settings import get_settings


def get_logger(name: str) -> logging.Logger:
    """Create or retrieve a configured logger.

    Never log full resume text, job description dumps, or API keys.
    """
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    settings = get_settings()
    level = getattr(logging, settings.log_level, logging.INFO)
    logger.setLevel(level)

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.propagate = False
    return logger
