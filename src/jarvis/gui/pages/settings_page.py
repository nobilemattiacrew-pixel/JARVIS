from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from jarvis.config.settings import AppSettings, SettingsManager


class SettingsPage(QWidget):
    def __init__(self, settings: SettingsManager) -> None:
        super().__init__()
        self.settings = settings

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)

        title = QLabel("Impostazioni")
        title.setObjectName("Title")
        layout.addWidget(title)

        form = QFormLayout()
        self.provider = QLineEdit(settings.settings.provider)
        self.model = QLineEdit(settings.settings.model)
        self.endpoint = QLineEdit(settings.settings.endpoint)
        self.language = QComboBox()
        self.language.addItems(["it", "en"])
        self.language.setCurrentText(settings.settings.language)
        self.theme = QComboBox()
        self.theme.addItems(["dark", "light"])
        self.theme.setCurrentText(settings.settings.theme)
        self.notifications = QCheckBox("Abilita notifiche desktop")
        self.notifications.setChecked(settings.settings.notifications_enabled)

        form.addRow("Provider", self.provider)
        form.addRow("Modello", self.model)
        form.addRow("Endpoint", self.endpoint)
        form.addRow("Lingua", self.language)
        form.addRow("Tema", self.theme)
        form.addRow("", self.notifications)
        layout.addLayout(form)

        key_status = QLabel(
            "Chiave API configurata tramite JARVIS_AI_API_KEY"
            if settings.api_key_is_configured()
            else "Chiave API non configurata (variabile JARVIS_AI_API_KEY)"
        )
        layout.addWidget(key_status)

        save = QPushButton("Salva impostazioni")
        save.clicked.connect(self.save_settings)
        layout.addWidget(save)
        layout.addStretch()

    def save_settings(self) -> None:
        updated = AppSettings(
            provider=self.provider.text().strip() or "openai",
            model=self.model.text().strip() or "gpt-4o-mini",
            endpoint=self.endpoint.text().strip() or "https://api.openai.com/v1",
            language=self.language.currentText(),
            theme=self.theme.currentText(),
            notifications_enabled=self.notifications.isChecked(),
        )
        self.settings.save(updated)
