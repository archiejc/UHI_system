"""
UHI System Logging Configuration.

This module provides structured JSON logging configuration for the application.
Logs are output in JSON format for easy parsing by log aggregation systems.
"""

import json
import logging
import sys
from datetime import datetime
from typing import Any, Dict

from pythonjsonlogger import jsonlogger

from .config import get_settings


def setup_logging() -> None:
    """
    Configure structured JSON logging for the application.

    Sets up a custom JSON formatter that outputs logs with:
    - timestamp: ISO 8601 format
    - level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    - module: Python module name
    - function: Function name
    - message: Log message
    - context: Additional context (if provided)

    Example output:
        {
            "timestamp": "2026-02-02T13:30:00.000Z",
            "level": "INFO",
            "module": "app.main",
            "function": "startup",
            "message": "Starting UHI System API",
            "context": {"port": 8000}
        }
    """
    settings = get_settings()

    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))

    # Remove existing handlers
    root_logger.handlers.clear()

    # Create console handler with JSON formatter
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))

    # Custom JSON formatter
    formatter = CustomJsonFormatter(
        timestamp=True,
        level=True,
        module=True,
        function=True,
        line_no=False
    )
    handler.setFormatter(formatter)

    root_logger.addHandler(handler)

    # Configure uvicorn loggers
    for logger_name in ["uvicorn", "uvicorn.access", "uvicorn.error"]:
        logger = logging.getLogger(logger_name)
        logger.setLevel(logging.INFO)
        logger.handlers.clear()
        logger.addHandler(handler)


class CustomJsonFormatter(jsonlogger.JsonFormatter):
    """
    Custom JSON formatter with additional fields.

    Extends pythonjsonlogger.JsonFormatter to add:
    - timestamp: ISO 8601 formatted timestamp
    - context: Additional context from log records
    """

    def add_fields(self, log_record: Dict[str, Any], record: logging.LogRecord, message_dict: Dict[str, Any]) -> None:
        """
        Add custom fields to the log record.

        Args:
            log_record: The log record dictionary to modify
            record: The original logging record
            message_dict: The message dictionary
        """
        super().add_fields(log_record, record, message_dict)

        # Add timestamp in ISO 8601 format
        if "timestamp" not in log_record:
            log_record["timestamp"] = datetime.utcnow().isoformat() + "Z"

        # Add context if extra fields were passed
        if hasattr(record, "context") and record.context:
            log_record["context"] = record.context


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance with the configured formatter.

    Args:
        name: Logger name (typically __name__ of the module)

    Returns:
        logging.Logger: Configured logger instance

    Example:
        >>> from app.core.logging import get_logger
        >>> logger = get_logger(__name__)
        >>> logger.info("Processing data", context={"records": 100})
    """
    return logging.getLogger(name)


class LoggerContextAdapter(logging.LoggerAdapter):
    """
    Logger adapter that adds context to each log message.

    This allows adding structured context to logs without passing it
    in every log call.

    Example:
        >>> logger = get_logger(__name__)
        >>> adapter = LoggerContextAdapter(logger, {"request_id": "123"})
        >>> adapter.info("Processing request")  # Will include request_id in context
    """

    def __init__(self, logger: logging.Logger, context: Dict[str, Any]) -> None:
        """
        Initialize the logger adapter with context.

        Args:
            logger: The base logger
            context: Default context to add to all messages
        """
        super().__init__(logger, {})
        self.context = context

    def process(self, msg: Any, kwargs: Dict[str, Any]) -> tuple[Any, Dict[str, Any]]:
        """
        Process the log message and add context.

        Args:
            msg: The log message
            kwargs: Additional keyword arguments

        Returns:
            Tuple of (message, modified kwargs)
        """
        # Merge default context with any extra context in kwargs
        extra = kwargs.get("extra", {})
        extra["context"] = {**self.context, **extra.get("context", {})}
        kwargs["extra"] = extra
        return msg, kwargs


def get_context_logger(name: str, context: Dict[str, Any]) -> logging.LoggerAdapter:
    """
    Get a logger adapter with default context.

    Args:
        name: Logger name (typically __name__)
        context: Default context dictionary

    Returns:
        logging.LoggerAdapter: Logger adapter with context

    Example:
        >>> adapter = get_context_logger(__name__, {"service": "uhi-system"})
        >>> adapter.info("Service starting")  # Will include {"service": "uhi-system"}
    """
    logger = get_logger(name)
    return LoggerContextAdapter(logger, context)
