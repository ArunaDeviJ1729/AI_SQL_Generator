"""
Logging setup and configuration for AI SQL Assistant backend.
Gracefully handles both Loguru (if available) and standard library logging with configurable LOG_LEVEL.
"""

import sys
import logging
from app.core.config import settings

log_level_name = getattr(settings, "LOG_LEVEL", "INFO").upper()
numeric_level = getattr(logging, log_level_name, logging.INFO)

try:
    from loguru import logger

    class InterceptHandler(logging.Handler):
        """Intercept standard library logging messages and pass them to Loguru."""

        def emit(self, record: logging.LogRecord) -> None:
            try:
                level = logger.level(record.levelname).name
            except ValueError:
                level = record.levelno

            frame, depth = logging.currentframe(), 2
            while frame.f_back and frame.f_code.co_filename == logging.__file__:
                frame = frame.f_back
                depth += 1

            logger.opt(depth=depth, exception=record.exc_info).log(
                level, record.getMessage()
            )

    def setup_logging():
        """Configure Loguru logger and intercept standard library logging."""
        logger.remove()

        log_format = (
            "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
            "<level>{message}</level>"
        )

        logger.add(
            sys.stdout,
            format=log_format,
            level=log_level_name,
            colorize=True,
            backtrace=True,
            diagnose=settings.DEBUG,
        )

        logging.basicConfig(handlers=[InterceptHandler()], level=0, force=True)
        for _log in ["uvicorn", "uvicorn.error", "uvicorn.access", "fastapi", "sqlalchemy.engine"]:
            _logger = logging.getLogger(_log)
            _logger.handlers = [InterceptHandler()]
            _logger.propagate = False

        return logger

except ImportError:
    # Standard library logging fallback
    logging.basicConfig(
        level=numeric_level,
        format="%(asctime)s | %(levelname)-8s | %(name)s:%(funcName)s:%(lineno)d - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    logger = logging.getLogger("ai_sql_assistant")

    def setup_logging():
        return logger
