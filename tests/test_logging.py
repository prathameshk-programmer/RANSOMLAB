
import logging
from logging.handlers import RotatingFileHandler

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


def get_rotating_handlers(logger):
    return [
        handler
        for handler in logger.handlers
        if isinstance(handler, RotatingFileHandler)
    ]


# --------------------------------------------------
# BASIC LOGGING TESTS
# --------------------------------------------------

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

    content = (tmp_path / "ransomlab.log").read_text(encoding="utf-8")

    assert "RANSOMLAB logging initialized." in content


def test_logger_records_info_messages(tmp_path, clean_ransomlab_logger):
    logger = setup_logging(log_dir=tmp_path)

    logger.info("Test application event.")

    content = (tmp_path / "ransomlab.log").read_text(encoding="utf-8")

    assert "INFO" in content
    assert "Test application event." in content


def test_logger_records_error_messages(tmp_path, clean_ransomlab_logger):
    logger = setup_logging(log_dir=tmp_path)

    logger.error("Test application error.")

    content = (tmp_path / "ransomlab.log").read_text(encoding="utf-8")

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


# --------------------------------------------------
# LOGGER NAMESPACE TESTS
# --------------------------------------------------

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


# --------------------------------------------------
# ROTATING HANDLER TESTS
# --------------------------------------------------

def test_logging_uses_rotating_file_handler(
    tmp_path,
    clean_ransomlab_logger
):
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


# --------------------------------------------------
# LOGGING RECONFIGURATION TESTS
# --------------------------------------------------

def test_switching_log_directory_replaces_old_handler(
    tmp_path,
    clean_ransomlab_logger
):
    first_directory = tmp_path / "first"
    second_directory = tmp_path / "second"

    logger = setup_logging(log_dir=first_directory)

    old_handler = get_rotating_handlers(logger)[0]

    setup_logging(log_dir=second_directory)

    handlers = get_rotating_handlers(logger)

    assert len(handlers) == 1
    assert handlers[0] is not old_handler
    assert old_handler not in logger.handlers
    assert old_handler.stream is None


def test_logging_after_directory_switch_uses_new_destination(
    tmp_path,
    clean_ransomlab_logger
):
    first_directory = tmp_path / "first"
    second_directory = tmp_path / "second"

    logger = setup_logging(log_dir=first_directory)

    setup_logging(log_dir=second_directory)

    logger.info("Message after logging destination switch.")

    first_content = (
        first_directory / "ransomlab.log"
    ).read_text(encoding="utf-8")

    second_content = (
        second_directory / "ransomlab.log"
    ).read_text(encoding="utf-8")

    assert "Message after logging destination switch." not in first_content
    assert "Message after logging destination switch." in second_content


def test_repeated_directory_switches_do_not_accumulate_handlers(
    tmp_path,
    clean_ransomlab_logger
):
    logger = clean_ransomlab_logger

    for directory_name in ("first", "second", "third", "fourth"):
        setup_logging(log_dir=tmp_path / directory_name)

        assert len(get_rotating_handlers(logger)) == 1


def test_reconfiguring_same_directory_reuses_handler(
    tmp_path,
    clean_ransomlab_logger
):
    logger = setup_logging(log_dir=tmp_path)

    original_handler = get_rotating_handlers(logger)[0]

    setup_logging(log_dir=tmp_path)

    handlers = get_rotating_handlers(logger)

    assert len(handlers) == 1
    assert handlers[0] is original_handler


def test_reconfiguring_same_directory_updates_logging_level(
    tmp_path,
    clean_ransomlab_logger
):
    logger = setup_logging(
        log_dir=tmp_path,
        level=logging.INFO
    )

    setup_logging(
        log_dir=tmp_path,
        level=logging.DEBUG
    )

    assert logger.level == logging.DEBUG


def test_directory_switch_does_not_duplicate_log_messages(
    tmp_path,
    clean_ransomlab_logger
):
    logger = setup_logging(log_dir=tmp_path / "first")

    setup_logging(log_dir=tmp_path / "second")

    logger.info("Single destination message.")

    content = (
        tmp_path / "second" / "ransomlab.log"
    ).read_text(encoding="utf-8")

    assert content.count("Single destination message.") == 1
