
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOG_DIR = PROJECT_ROOT / "data" / "logs"
LOG_FILENAME = "ransomlab.log"

MAX_LOG_SIZE = 1_000_000
BACKUP_COUNT = 3


def setup_logging(log_dir=None, level=logging.INFO):
    """Configure rotating file logging for the RANSOMLAB application."""
    logger = logging.getLogger("ransomlab")
    logger.setLevel(level)
    logger.propagate = False

    target_dir = (
        Path(log_dir).resolve()
        if log_dir is not None
        else DEFAULT_LOG_DIR.resolve()
    )

    target_dir.mkdir(parents=True, exist_ok=True)

    log_path = (target_dir / LOG_FILENAME).resolve()

    # Reuse an existing handler only when it targets this exact log file.
    for handler in logger.handlers:
        if (
            isinstance(handler, RotatingFileHandler)
            and Path(handler.baseFilename).resolve() == log_path
        ):
            return logger

    handler = RotatingFileHandler(
        log_path,
        maxBytes=MAX_LOG_SIZE,
        backupCount=BACKUP_COUNT,
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    handler.setFormatter(formatter)
    logger.addHandler(handler)

    logger.info("RANSOMLAB logging initialized.")

    return logger


def get_logger(name):
    """Return a logger within the RANSOMLAB logging hierarchy."""
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Logger name must be a non-empty string.")

    if name == "ransomlab":
        return logging.getLogger("ransomlab")

    if name.startswith("ransomlab."):
        return logging.getLogger(name)

    return logging.getLogger(f"ransomlab.{name}")
