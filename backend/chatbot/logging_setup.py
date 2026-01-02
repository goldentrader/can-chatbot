# Logging Configuration for CAN 2025 Chatbot

import logging
import logging.handlers
import os
import json
from datetime import datetime


class JSONFormatter(logging.Formatter):
    """Custom formatter to output JSON logs."""

    def format(self, record):
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        if hasattr(record, "extra"):
            log_data.update(record.extra)
        return json.dumps(log_data)


def setup_logging():
    """Configure logging for development and production."""
    log_level = os.getenv("LOG_LEVEL", "INFO")

    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # Console handler (JSON format)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    json_formatter = JSONFormatter()
    console_handler.setFormatter(json_formatter)
    root_logger.addHandler(console_handler)

    # File handler (optional)
    if os.getenv("LOG_FILE"):
        file_handler = logging.handlers.RotatingFileHandler(
            os.getenv("LOG_FILE", "chatbot.log"),
            maxBytes=10485760,  # 10MB
            backupCount=5,
        )
        file_handler.setLevel(log_level)
        file_handler.setFormatter(json_formatter)
        root_logger.addHandler(file_handler)

    # Django logger
    django_logger = logging.getLogger("django")
    django_logger.setLevel(log_level)

    # Azure logger
    azure_logger = logging.getLogger("azure")
    azure_logger.setLevel(log_level)

    # Chatbot logger
    chatbot_logger = logging.getLogger("chatbot")
    chatbot_logger.setLevel(log_level)
