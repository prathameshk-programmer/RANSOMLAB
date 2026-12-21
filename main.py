
import sys
import logging

from PySide6.QtWidgets import QApplication

from ransomlab.logging_config import setup_logging
from ransomlab.ui import RansomLabWindow


def main():
    logger = setup_logging()
    logger.info("Starting RANSOMLAB application.")

    try:
        app = QApplication(sys.argv)
        app.setApplicationName("RANSOMLAB Blackout Edition")

        window = RansomLabWindow()
        window.show()

        logger.info("RANSOMLAB main window initialized.")

        exit_code = app.exec()

        logger.info(
            "RANSOMLAB application closed with exit code %s.",
            exit_code
        )

        return exit_code

    except Exception:
        logger.exception("An unexpected application error occurred.")
        raise


if __name__ == "__main__":
    raise SystemExit(main())
