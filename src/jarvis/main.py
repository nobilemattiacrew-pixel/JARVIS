import os
import sys

from PyQt6.QtWidgets import QApplication

from jarvis.core.application import create_application


def main() -> int:
    if sys.platform.startswith("win") and "QT_QPA_PLATFORM" not in os.environ:
        os.environ["QT_QPA_PLATFORM"] = "windows"
    app = QApplication.instance() or QApplication(sys.argv)
    application = create_application(app)
    return application.run()


if __name__ == "__main__":
    raise SystemExit(main())
