import logging
import sys
from pathlib import Path
from typing import Final

LOG_FORMAT: Final[str] = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_DATE_FORMAT: Final[str] = "%Y-%m-%d %H:%M:%S"
DEFAULT_LOG_LEVEL: Final[int] = logging.INFO

LOG_LEVEL_MAPPING: Final[dict[str, int]] = {
    "debug": logging.DEBUG,
    "info": logging.INFO,
    "warning": logging.WARNING,
    "error": logging.ERROR,
    "critical": logging.CRITICAL,
}


class ColorFormatter(logging.Formatter):
    """Color log level names in terminal output."""

    _RESET: Final[str] = "\033[0m"
    _LEVEL_COLORS: Final[dict[int, str]] = {
        logging.DEBUG: "\033[90m",
        logging.INFO: "\033[32m",
        logging.WARNING: "\033[33m",
        logging.ERROR: "\033[31m",
        logging.CRITICAL: "\033[1;31m",
    }

    def __init__(self, *args: object, use_colors: bool, **kwargs: object) -> None:
        super().__init__(*args, **kwargs)
        self._use_colors = use_colors

    def format(self, record: logging.LogRecord) -> str:
        if not self._use_colors or (color := self._LEVEL_COLORS.get(record.levelno)) is None:
            return super().format(record)

        original_level_name = record.levelname
        record.levelname = f"{color}{original_level_name}{self._RESET}"
        try:
            return super().format(record)
        finally:
            record.levelname = original_level_name


def get_root_logger() -> logging.Logger:
    root_module_name = __name__.split(".")[0]
    return logging.getLogger(root_module_name)


def setup_logging(
    name: str | None = None,
    log_file_path: Path | None = None,
    level: int = DEFAULT_LOG_LEVEL,
) -> None:
    """Logger configuration for cli runner."""
    root_logger = logging.getLogger(name) if name is not None else get_root_logger()
    root_logger.setLevel(level)
    setup_console_logging(root_logger, level)

    if log_file_path is not None:
        setup_file_logging(root_logger, log_file_path, level)


def setup_file_logging(logger: logging.Logger, log_file_path: Path, level: int = DEFAULT_LOG_LEVEL) -> None:
    file_handler = logging.FileHandler(log_file_path)
    file_handler.setLevel(level)
    formatter = logging.Formatter(LOG_FORMAT, datefmt=LOG_DATE_FORMAT)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)


def setup_console_logging(logger: logging.Logger, level: int = DEFAULT_LOG_LEVEL) -> None:
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    formatter = ColorFormatter(LOG_FORMAT, datefmt=LOG_DATE_FORMAT, use_colors=sys.stdout.isatty())
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)


def tear_down_logger(name: str | None) -> None:
    """Shut down logger to release log file handler and close the process."""
    logger = logging.getLogger(name) if name is not None else get_root_logger()
    handlers = logger.handlers
    for handler in handlers:
        logger.removeHandler(handler)
        handler.close()
