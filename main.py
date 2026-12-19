
import sys

from PySide6.QtWidgets import QApplication
from ransomlab.ui import RansomLabWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("RANSOMLAB Blackout Edition")

    window = RansomLabWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
