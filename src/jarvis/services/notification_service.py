from __future__ import annotations

import logging

from PyQt6.QtCore import QObject, QTimer
from PyQt6.QtGui import QColor, QIcon, QPixmap
from PyQt6.QtWidgets import QApplication, QSystemTrayIcon

from jarvis.database.connection import Database
from jarvis.database.repositories.reminder_repository import ReminderRepository


class ReminderNotificationService(QObject):
    def __init__(self, database: Database, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.database = database
        self.logger = logging.getLogger("jarvis")
        self.tray = QSystemTrayIcon(self)
        app = QApplication.instance()
        if app is not None:
            self.tray.setIcon(app.windowIcon())
        if self.tray.icon().isNull():
            pixmap = QPixmap(32, 32)
            color = app.palette().highlight().color() if app is not None else QColor("#38a7ff")
            pixmap.fill(color)
            self.tray.setIcon(QIcon(pixmap))
        self.tray.setToolTip("JARVIS")
        self.timer = QTimer(self)
        self.timer.setInterval(30_000)
        self.timer.timeout.connect(self.check_due_reminders)

    def start(self) -> None:
        self.tray.show()
        self.check_due_reminders()
        self.timer.start()

    def stop(self) -> None:
        self.timer.stop()
        self.tray.hide()

    def check_due_reminders(self) -> None:
        with self.database.create_session() as session:
            repository = ReminderRepository(session)
            due = repository.due()
            for reminder in due:
                if QSystemTrayIcon.supportsMessages():
                    self.tray.showMessage(
                        "Promemoria JARVIS",
                        reminder.title,
                        QSystemTrayIcon.MessageIcon.Information,
                        10_000,
                    )
                repository.mark_notified(reminder)
                self.logger.info("Reminder notified: id=%s", reminder.id)
