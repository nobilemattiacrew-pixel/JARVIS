from __future__ import annotations

from PyQt6.QtWidgets import QApplication

from jarvis.config.settings import SettingsManager
from jarvis.database.connection import Database
from jarvis.gui.app_window import AppWindow
from jarvis.services.notification_service import ReminderNotificationService
from jarvis.utils.logger import configure_logging


class Application:
    def __init__(self, qt_app: QApplication) -> None:
        self.qt_app = qt_app
        configure_logging()
        self.settings = SettingsManager()
        self.database = Database()
        self.notification_service = ReminderNotificationService(self.database)
        self.window = AppWindow(self.settings, self.database, self.notification_service)
        self.notification_service.start()

    def run(self) -> int:
        self.window.show()
        return self.qt_app.exec()


def create_application(qt_app: QApplication) -> Application:
    return Application(qt_app)
