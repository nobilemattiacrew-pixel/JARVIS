import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication

from jarvis.config.settings import SettingsManager
from jarvis.database.connection import Database
from jarvis.gui.app_window import AppWindow


def test_main_window_navigation(tmp_path):
    app = QApplication.instance() or QApplication([])
    database = Database(tmp_path / "test.sqlite3")
    window = AppWindow(SettingsManager(tmp_path), database)

    assert window.windowTitle() == "JARVIS"
    assert window.pages.count() == 4

    window.navigate("Personale")
    assert window.pages.currentIndex() == 1
    assert window.header_title.text() == "Personale"
