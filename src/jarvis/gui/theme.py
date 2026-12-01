from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtWidgets import QApplication


DARK_STYLESHEET = """
QWidget { background: #09111f; color: #dcecff; font-family: "Segoe UI"; font-size: 14px; }
#Sidebar { background: #0d1929; border-right: 1px solid #1a3150; }
#Header { background: #0d1929; border-bottom: 1px solid #1a3150; }
QPushButton { background: #13243a; border: 1px solid #21466e; border-radius: 8px; padding: 10px 14px; }
QPushButton:hover { background: #183253; border-color: #38a7ff; }
QPushButton:checked { background: #0d3e68; border-color: #38a7ff; color: #78caff; }
QLineEdit, QTextEdit, QPlainTextEdit, QComboBox { background: #101e30; border: 1px solid #254765; border-radius: 8px; padding: 9px; selection-background-color: #17699f; }
QLabel#Title { color: #74c6ff; font-size: 24px; font-weight: 600; }
QFrame#Card { background: #0d1929; border: 1px solid #1a3150; border-radius: 12px; }
"""

LIGHT_STYLESHEET = DARK_STYLESHEET.replace("#09111f", "#edf4fb").replace("#dcecff", "#15324d").replace("#0d1929", "#f8fbfe").replace("#101e30", "#ffffff")


def apply_theme(app: QApplication, theme: str) -> None:
    app.setStyleSheet(DARK_STYLESHEET if theme == "dark" else LIGHT_STYLESHEET)
