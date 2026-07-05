import orjson
import logging
from logging import LogRecord
from typing import ClassVar
from app.core.settings import settings


class JSONFormatter(logging.Formatter):
    """JSON formatter for the bot."""

    def format(self, record: LogRecord) -> str:
        """Format the log record as JSON."""
        message = record.getMessage()
        data = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "name": record.name,
            "message": message,
            "module": record.module,
            "funcName": record.funcName,
            "lineno": record.lineno,
        }
        if record.exc_info:
            data["exc_info"] = self.formatException(record.exc_info)

        return orjson.dumps(data).decode()


class ColoredFormatter(logging.Formatter):
    """Colored formatter for development."""

    COLORS: ClassVar[dict[str, str]] = {
        "DEBUG": "\033[36m",  # Cyan
        "INFO": "\033[32m",  # Green
        "WARNING": "\033[33m",  # Yellow
        "ERROR": "\033[31m",  # Red
        "CRITICAL": "\033[1;31m",  # Bold Red
    }
    RESET: ClassVar[str] = "\033[0m"

    def format(self, record: LogRecord) -> str:
        """Format the log record with colors."""
        levelname = record.levelname
        if levelname in self.COLORS:
            record.levelname = f"{self.COLORS[levelname]}{levelname}{self.RESET}"

        result = super().format(record)
        record.levelname = levelname  # Reset for other handlers
        return result


def _setup_logging() -> None:
    """Set up logging configuration."""
    log_level = getattr(logging, settings.log_level.upper(), logging.INFO)

    handler = logging.StreamHandler()

    formatter: logging.Formatter

    if settings.environment.upper() == "DEVELOPMENT":
        log_format = "%(asctime)s | %(levelname)-18s | %(name)s:%(funcName)s:%(lineno)d - %(message)s"
        formatter = ColoredFormatter(log_format)
    else:
        formatter = JSONFormatter()

    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.handlers.clear()  # Remove existing handlers
    root_logger.addHandler(handler)
    root_logger.setLevel(log_level)

    # Silence noisy loggers
    logging.getLogger("telethon").setLevel(logging.INFO)
    logging.getLogger("motor").setLevel(logging.WARNING)
    logging.getLogger("pymongo").setLevel(logging.WARNING)


_setup_logging()

get_logger = logging.getLogger
