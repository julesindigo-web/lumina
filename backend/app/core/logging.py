"""
Structured logging configuration using python-json-logger.

Provides JSON-formatted logs for Cloud Logging integration.
"""

import json
import logging
import sys
from datetime import datetime
from typing import Any, Dict

from pythonjsonlogger import jsonlogger


class LuminaJsonFormatter(jsonlogger.JsonFormatter):
    """Custom JSON formatter for LUMINA logs."""

    def add_fields(
        self,
        log_record: Dict[str, Any],
        record: logging.LogRecord,
        message_dict: Dict[str, Any],
    ) -> None:
        """Add custom fields to log record."""
        super().add_fields(log_record, record, message_dict)

        # Add standard fields
        log_record["timestamp"] = datetime.utcnow().isoformat() + "Z"
        log_record["level"] = record.levelname
        log_record["logger"] = record.name

        # Add LUMINA-specific fields
        log_record["service"] = "lumina-backend"
        log_record["environment"] = record.environment if hasattr(record, "environment") else None
        log_record["session_id"] = record.session_id if hasattr(record, "session_id") else None
        log_record["soul"] = record.soul if hasattr(record, "soul") else None

        # Remove internal fields
        log_record.pop("message", None)  # We use 'msg' field instead
        log_record["message"] = record.getMessage()


def setup_logging(
    level: str = "INFO",
    environment: str = "development",
) -> None:
    """
    Configure structured JSON logging.

    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        environment: Environment name for log filtering
    """
    # Create handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level.upper())

    # Set formatter
    formatter = LuminaJsonFormatter(
        fmt="%(timestamp)s %(level)s %(service)s %(message)s",
    )
    handler.setFormatter(formatter)

    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(level.upper())

    # Configure our app logger
    app_logger = logging.getLogger("app")
    app_logger.setLevel(level.upper())

    # Log startup
    app_logger.info(
        "Logging configured",
        extra={
            "environment": environment,
            "level": level,
        },
    )


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger with LUMINA-specific context.

    Args:
        name: Logger name (usually __name__)

    Returns:
        Configured logger instance
    """
    return logging.getLogger(name)
