from PyQt6.QtWidgets import QLabel, QPlainTextEdit, QPushButton, QVBoxLayout, QWidget

from jarvis.config.settings import SettingsManager


class GeneralPage(QWidget):
    def __init__(self, settings: SettingsManager) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)

        title = QLabel("Generale")
        title.setObjectName("Title")
        layout.addWidget(title)

        status = QLabel("Il motore AI sarà disponibile nella fase successiva.")
        layout.addWidget(status)

        self.chat = QPlainTextEdit()
        self.chat.setPlaceholderText("Conversa con JARVIS...")
        self.chat.setReadOnly(True)
        layout.addWidget(self.chat)

        input_row = QWidget()
        input_layout = QVBoxLayout(input_row)
        input_layout.setContentsMargins(0, 0, 0, 0)
        self.message = QPlainTextEdit()
        self.message.setFixedHeight(92)
        self.message.setPlaceholderText("Scrivi un messaggio...")
        input_layout.addWidget(self.message)

        send = QPushButton("Invia")
        send.setEnabled(False)
        input_layout.addWidget(send)
        layout.addWidget(input_row)
