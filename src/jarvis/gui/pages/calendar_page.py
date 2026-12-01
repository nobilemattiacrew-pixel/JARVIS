from __future__ import annotations

import calendar
from datetime import date, datetime, time

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from jarvis.database.connection import Database
from jarvis.database.models import CalendarEvent
from jarvis.database.repositories.calendar_repository import CalendarRepository


class EventDialog(QDialog):
    def __init__(self, event: CalendarEvent | None = None, selected_date: date | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Appuntamento")
        self.setMinimumWidth(480)
        layout = QFormLayout(self)
        initial_start = event.start_datetime if event else datetime.combine(selected_date or date.today(), time(9, 0))
        initial_end = event.end_datetime if event else datetime.combine(selected_date or date.today(), time(10, 0))
        self.title = QLineEdit(event.title if event else "")
        self.description = QPlainTextEdit(event.description if event else "")
        self.description.setFixedHeight(90)
        self.date = QLineEdit(initial_start.strftime("%Y-%m-%d"))
        self.start = QLineEdit(initial_start.strftime("%H:%M"))
        self.end = QLineEdit(initial_end.strftime("%H:%M"))
        self.location = QLineEdit(event.location if event else "")
        self.category = QComboBox()
        self.category.addItems(["Generale", "Lavoro", "Personale", "Salute", "Altro"])
        self.category.setCurrentText(event.category if event else "Generale")
        layout.addRow("Titolo", self.title)
        layout.addRow("Descrizione", self.description)
        layout.addRow("Data", self.date)
        layout.addRow("Ora inizio", self.start)
        layout.addRow("Ora fine", self.end)
        layout.addRow("Luogo", self.location)
        layout.addRow("Categoria", self.category)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def values(self) -> dict:
        try:
            day = datetime.strptime(self.date.text().strip(), "%Y-%m-%d").date()
            start_time = datetime.strptime(self.start.text().strip(), "%H:%M").time()
            end_time = datetime.strptime(self.end.text().strip(), "%H:%M").time()
        except ValueError as error:
            raise ValueError("Usa il formato YYYY-MM-DD per la data e HH:MM per gli orari") from error
        start_datetime = datetime.combine(day, start_time)
        end_datetime = datetime.combine(day, end_time)
        return {
            "title": self.title.text(),
            "description": self.description.toPlainText(),
            "start_datetime": start_datetime,
            "end_datetime": end_datetime,
            "location": self.location.text(),
            "category": self.category.currentText(),
        }


class CalendarPage(QWidget):
    def __init__(self, database: Database) -> None:
        super().__init__()
        self.database = database
        self.display_month = date.today().replace(day=1)
        self.selected_date = date.today()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        title = QLabel("Calendario")
        title.setObjectName("Title")
        layout.addWidget(title)

        navigation = QHBoxLayout()
        previous = QPushButton("‹")
        previous.setFixedWidth(48)
        previous.clicked.connect(self.previous_month)
        next_button = QPushButton("›")
        next_button.setFixedWidth(48)
        next_button.clicked.connect(self.next_month)
        self.month_label = QLabel()
        self.month_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        today = QPushButton("Oggi")
        today.clicked.connect(self.go_today)
        navigation.addWidget(previous)
        navigation.addWidget(self.month_label)
        navigation.addWidget(next_button)
        navigation.addStretch()
        navigation.addWidget(today)
        layout.addLayout(navigation)

        body = QHBoxLayout()
        calendar_card = QWidget()
        calendar_card.setObjectName("Card")
        calendar_layout = QVBoxLayout(calendar_card)
        self.week_labels = QGridLayout()
        calendar_layout.addLayout(self.week_labels)
        self.calendar_grid = QGridLayout()
        calendar_layout.addLayout(self.calendar_grid)

        side = QWidget()
        side.setObjectName("Card")
        side.setFixedWidth(340)
        side_layout = QVBoxLayout(side)
        self.day_label = QLabel()
        font = self.day_label.font()
        font.setBold(True)
        font.setPointSize(14)
        self.day_label.setFont(font)
        add = QPushButton("Nuovo appuntamento")
        add.clicked.connect(self.create_event)
        self.event_list = QListWidget()
        edit = QPushButton("Modifica")
        edit.clicked.connect(self.edit_event)
        delete = QPushButton("Elimina")
        delete.clicked.connect(self.delete_event)
        side_layout.addWidget(self.day_label)
        side_layout.addWidget(add)
        side_layout.addWidget(self.event_list)
        side_layout.addWidget(edit)
        side_layout.addWidget(delete)

        body.addWidget(calendar_card)
        body.addWidget(side)
        layout.addLayout(body)
        self.refresh()

    def previous_month(self) -> None:
        if self.display_month.month == 1:
            self.display_month = self.display_month.replace(year=self.display_month.year - 1, month=12)
        else:
            self.display_month = self.display_month.replace(month=self.display_month.month - 1)
        self.refresh()

    def next_month(self) -> None:
        if self.display_month.month == 12:
            self.display_month = self.display_month.replace(year=self.display_month.year + 1, month=1)
        else:
            self.display_month = self.display_month.replace(month=self.display_month.month + 1)
        self.refresh()

    def go_today(self) -> None:
        self.selected_date = date.today()
        self.display_month = self.selected_date.replace(day=1)
        self.refresh()

    def refresh(self) -> None:
        month_name = calendar.month_name[self.display_month.month].capitalize()
        self.month_label.setText(f"{month_name} {self.display_month.year}")
        for index in range(self.week_labels.count()):
            widget = self.week_labels.itemAt(index).widget()
            if widget:
                widget.deleteLater()
        for column, name in enumerate(("Lun", "Mar", "Mer", "Gio", "Ven", "Sab", "Dom")):
            label = QLabel(name)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.week_labels.addWidget(label, 0, column)

        for index in range(self.calendar_grid.count()):
            item = self.calendar_grid.itemAt(index)
            if item and item.widget():
                item.widget().deleteLater()

        month_start = self.display_month
        first_weekday = (month_start.weekday()) % 7
        days_in_month = calendar.monthrange(month_start.year, month_start.month)[1]
        for position in range(first_weekday + days_in_month):
            row, column = divmod(position, 7)
            if position < first_weekday:
                continue
            day_number = position - first_weekday + 1
            day = date(month_start.year, month_start.month, day_number)
            button = QPushButton(str(day_number))
            button.setCheckable(True)
            button.setFixedHeight(58)
            button.setChecked(day == self.selected_date)
            if day == date.today():
                button.setStyleSheet("border: 2px solid #38a7ff;")
            button.clicked.connect(lambda _checked=False, d=day: self.select_day(d))
            self.calendar_grid.addWidget(button, row + 1, column)
        self.refresh_day()

    def select_day(self, day: date) -> None:
        self.selected_date = day
        self.refresh()

    def refresh_day(self) -> None:
        self.day_label.setText(self.selected_date.strftime("%A %d %B %Y").capitalize())
        self.event_list.clear()
        with self.database.create_session() as session:
            events = [
                event for event in CalendarRepository(session).list()
                if event.start_datetime.date() == self.selected_date
            ]
            for event in events:
                item = QListWidgetItem(
                    f"{event.start_datetime.strftime('%H:%M')}–{event.end_datetime.strftime('%H:%M')}  {event.title}\n"
                    f"{event.location or 'Senza luogo'} • {event.category}"
                )
                item.setData(Qt.ItemDataRole.UserRole, event.id)
                self.event_list.addItem(item)

    def selected_event_id(self) -> int | None:
        item = self.event_list.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def create_event(self) -> None:
        dialog = EventDialog(selected_date=self.selected_date, parent=self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            values = dialog.values()
            with self.database.create_session() as session:
                CalendarRepository(session).create(**values)
            self.refresh()
        except ValueError as error:
            QMessageBox.critical(self, "Errore", str(error))

    def edit_event(self) -> None:
        event_id = self.selected_event_id()
        if event_id is None:
            return
        with self.database.create_session() as session:
            repository = CalendarRepository(session)
            event = repository.get(event_id)
            if event is None:
                return
            dialog = EventDialog(event, self.selected_date, self)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                try:
                    repository.update(event, **dialog.values())
                except ValueError as error:
                    QMessageBox.critical(self, "Errore", str(error))
                    return
        self.refresh()

    def delete_event(self) -> None:
        event_id = self.selected_event_id()
        if event_id is None:
            return
        if QMessageBox.question(self, "Elimina appuntamento", "Eliminare definitivamente questo appuntamento?") != QMessageBox.StandardButton.Yes:
            return
        with self.database.create_session() as session:
            repository = CalendarRepository(session)
            event = repository.get(event_id)
            if event:
                repository.delete(event)
        self.refresh()
