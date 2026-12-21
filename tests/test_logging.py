
import logging

import pytest

from ransomlab.logging_config import setup_logging, get_logger


@pytest.fixture
def clean_ransomlab_logger():
    """Provide an isolated RANSOMLAB logger for each test."""
    logger = logging.getLogger("ransomlab")

    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()

    yield logger

    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()


def test_logging_creates_log_directory(tmp_path, clean_ransomlab_logger):
    log_dir = tmp_path / "logs"

    setup_logging(log_dir=log_dir)

    assert log_dir.exists()
    assert log_dir.is_dir()


def test_logging_creates_log_file(tmp_path, clean_ransomlab_logger):
    setup_logging(log_dir=tmp_path)

    log_file = tmp_path / "ransomlab.log"

    assert log_file.exists()
    assert log_file.is_file()


def test_logging_records_initialization_message(
    tmp_path,
    clean_ransomlab_logger
):
    setup_logging(log_dir=tmp_path)

    log_file = tmp_path / "ransomlab.log"
    content = log_file.read_text(encoding="utf-8")

    assert "RANSOMLAB logging initialized." in content


def test_logger_records_info_messages(
    tmp_path,
    clean_ransomlab_logger
):
    logger = setup_logging(log_dir=tmp_path)

    logger.info("Test application event.")

    content = (tmp_path / "ransomlab.log").read_text(
        encoding="utf-8"
    )

    assert "INFO" in content
    assert "Test application event." in content


def test_logger_records_error_messages(
    tmp_path,
    clean_ransomlab_logger
):
    logger = setup_logging(log_dir=tmp_path)

    logger.error("Test application error.")

    content = (tmp_path / "ransomlab.log").read_text(
        encoding="utf-8"
    )

    assert "ERROR" in content
    assert "Test application error." in content


def test_logging_does_not_add_duplicate_handlers(
    tmp_path,
    clean_ransomlab_logger
):
    first_logger = setup_logging(log_dir=tmp_path)
    initial_handler_count = len(first_logger.handlers)

    second_logger = setup_logging(log_dir=tmp_path)

    assert first_logger is second_logger
    assert len(second_logger.handlers) == initial_handler_count


def test_logger_uses_ransomlab_namespace():
    logger = get_logger("storage")

    assert logger.name == "ransomlab.storage"


def test_logger_accepts_existing_ransomlab_namespace():
    logger = get_logger("ransomlab.detector")

    assert logger.name == "ransomlab.detector"


def test_logger_returns_root_ransomlab_logger():
    logger = get_logger("ransomlab")

    assert logger.name == "ransomlab"


@pytest.mark.parametrize(
    "invalid_name",
    ["", " ", None, 123]
)
def test_logger_rejects_invalid_names(invalid_name):
    with pytest.raises(ValueError):
        get_logger(invalid_name)


def test_logging_uses_rotating_file_handler(
    tmp_path,
    clean_ransomlab_logger
):
    from logging.handlers import RotatingFileHandler

    logger = setup_logging(log_dir=tmp_path)

    assert any(
        isinstance(handler, RotatingFileHandler)
        for handler in logger.handlers
    )


def test_logging_file_uses_utf8_encoding(
    tmp_path,
    clean_ransomlab_logger
):
    logger = setup_logging(log_dir=tmp_path)

    logger.info("Logging test — UTF-8 support.")

    content = (tmp_path / "ransomlab.log").read_text(
        encoding="utf-8"
    )

    assert "UTF-8 support" in content
