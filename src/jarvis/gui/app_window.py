from __future__ import annotations

import logging

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from jarvis.config.settings import SettingsManager
from jarvis.database.connection import Database
from jarvis.gui.pages.general_page import GeneralPage
from jarvis.gui.pages.personal_page import PersonalPage
from jarvis.gui.pages.calendar_page import CalendarPage
from jarvis.gui.pages.settings_page import SettingsPage
from jarvis.gui.theme import apply_theme


class AppWindow(QMainWindow):
    def __init__(
        self,
        settings: SettingsManager,
        database: Database | None = None,
        notification_service=None,
    ) -> None:
        super().__init__()
        self.settings = settings
        self.notification_service = notification_service
        self.database = database or Database()
        self.logger = logging.getLogger("jarvis")
        self.qt_app = QApplication.instance()
        if self.qt_app is None:
            raise RuntimeError("QApplication must be created before AppWindow")
        self.setWindowTitle("JARVIS")
        self.resize(1180, 720)

        root = QWidget()
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(210)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(18, 22, 18, 18)
        sidebar_layout.setSpacing(8)

        brand = QLabel("JARVIS")
        brand.setObjectName("Title")
        brand.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(brand)
        sidebar_layout.addSpacing(24)

        self.nav_buttons: dict[str, QPushButton] = {}
        for name in ("Generale", "Personale", "Calendario"):
            button = QPushButton(name)
            button.setCheckable(True)
            button.clicked.connect(lambda _checked=False, n=name: self.navigate(n))
            sidebar_layout.addWidget(button)
            self.nav_buttons[name] = button

        sidebar_layout.addStretch()
        status = QLabel("● Sistema pronto")
        status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(status)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        header = QWidget()
        header.setObjectName("Header")
        header.setFixedHeight(64)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 0, 24, 0)
        self.header_title = QLabel("Generale")
        self.header_title.setObjectName("Title")
        header_layout.addWidget(self.header_title)
        header_layout.addStretch()

        settings_button = QPushButton("Impostazioni")
        settings_button.clicked.connect(lambda: self.navigate("Impostazioni"))
        header_layout.addWidget(settings_button)

        self.pages = QStackedWidget()
        self.pages.addWidget(GeneralPage(settings))
        self.pages.addWidget(PersonalPage(self.database))
        self.pages.addWidget(CalendarPage(self.database))
        self.pages.addWidget(SettingsPage(settings))

        content_layout.addWidget(header)
        content_layout.addWidget(self.pages)
        root_layout.addWidget(sidebar)
        root_layout.addWidget(content)
        self.setCentralWidget(root)

        apply_theme(self.qt_app, settings.settings.theme)
        self.navigate("Generale")

    def navigate(self, name: str) -> None:
        pages = {"Generale": 0, "Personale": 1, "Calendario": 2, "Impostazioni": 3}
        index = pages[name]
        self.pages.setCurrentIndex(index)
        self.header_title.setText(name)
        for button_name, button in self.nav_buttons.items():
            button.setChecked(button_name == name)
        self.logger.info("Navigated to %s", name)

    def closeEvent(self, event) -> None:
        self.logger.info("JARVIS window closing")
        if self.notification_service is not None:
            self.notification_service.stop()
        super().closeEvent(event)
