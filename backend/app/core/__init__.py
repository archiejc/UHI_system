"""
UHI System Core Module.

Provides configuration and logging utilities for the application.
"""

from .config import Settings, get_settings, settings
from .logging import (
    LoggerContextAdapter,
    get_context_logger,
    get_logger,
    setup_logging,
)

__all__ = [
    # Config
    "Settings",
    "get_settings",
    "settings",
    # Logging
    "LoggerContextAdapter",
    "get_context_logger",
    "get_logger",
    "setup_logging",
]
