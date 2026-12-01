from __future__ import annotations

from datetime import datetime

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)
from PyQt6.QtGui import QFont

from jarvis.database.connection import Database
from jarvis.database.models import Task
from jarvis.database.repositories.note_repository import NoteRepository
from jarvis.database.repositories.reminder_repository import ReminderRepository
from jarvis.database.repositories.task_repository import TaskRepository


class TaskDialog(QDialog):
    def __init__(self, task: Task | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Attività")
        self.setMinimumWidth(460)
        layout = QFormLayout(self)
        self.title = QLineEdit(task.title if task else "")
        self.description = QPlainTextEdit(task.description if task else "")
        self.description.setFixedHeight(100)
        self.priority = QComboBox()
        self.priority.addItems(["Bassa", "Media", "Alta"])
        self.priority.setCurrentText(task.priority if task else "Media")
        self.status = QComboBox()
        self.status.addItems(["Da iniziare", "In corso", "Completata"])
        self.status.setCurrentText(task.status if task else "Da iniziare")
        self.due_date = QLineEdit(task.due_date.strftime("%Y-%m-%d %H:%M") if task and task.due_date else "")
        self.due_date.setPlaceholderText("YYYY-MM-DD HH:MM")
        layout.addRow("Titolo", self.title)
        layout.addRow("Descrizione", self.description)
        layout.addRow("Priorità", self.priority)
        layout.addRow("Stato", self.status)
        layout.addRow("Scadenza", self.due_date)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def values(self) -> dict:
        due = None
        text = self.due_date.text().strip()
        if text:
            try:
                due = datetime.strptime(text, "%Y-%m-%d %H:%M")
            except ValueError as error:
                raise ValueError("Scadenza non valida: usa YYYY-MM-DD HH:MM") from error
        return {
            "title": self.title.text(),
            "description": self.description.toPlainText(),
            "priority": self.priority.currentText(),
            "status": self.status.currentText(),
            "due_date": due,
        }


class TaskPage(QWidget):
    def __init__(self, database: Database) -> None:
        super().__init__()
        self.database = database
        layout = QVBoxLayout(self)
        controls = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Cerca attività")
        self.status_filter = QComboBox()
        self.status_filter.addItems(["Tutti", "Non completate", "Completate"])
        self.sort = QComboBox()
        self.sort.addItems(["Scadenza", "Priorità"])
        add = QPushButton("Nuova attività")
        add.clicked.connect(self.create_task)
        controls.addWidget(self.search)
        controls.addWidget(self.status_filter)
        controls.addWidget(self.sort)
        controls.addWidget(add)
        layout.addLayout(controls)
        self.list = QListWidget()
        layout.addWidget(self.list)
        actions = QHBoxLayout()
        self.edit_button = QPushButton("Modifica")
        self.complete_button = QPushButton("Completa")
        self.delete_button = QPushButton("Elimina")
        self.edit_button.clicked.connect(self.edit_task)
        self.complete_button.clicked.connect(self.complete_task)
        self.delete_button.clicked.connect(self.delete_task)
        actions.addWidget(self.edit_button)
        actions.addWidget(self.complete_button)
        actions.addWidget(self.delete_button)
        actions.addStretch()
        layout.addLayout(actions)
        self.search.textChanged.connect(self.refresh)
        self.status_filter.currentTextChanged.connect(self.refresh)
        self.sort.currentTextChanged.connect(self.refresh)
        self.refresh()

    def refresh(self) -> None:
        self.list.clear()
        with self.database.create_session() as session:
            tasks = TaskRepository(session).list(
                search=self.search.text().strip(),
                status=self.status_filter.currentText(),
                sort_by=self.sort.currentText(),
            )
            for task in tasks:
                due = task.due_date.strftime("%d/%m/%Y %H:%M") if task.due_date else "Nessuna scadenza"
                item = QListWidgetItem(
                    f"{task.title}\n{task.description or 'Nessuna descrizione'}\n"
                    f"{task.priority} • {task.status} • {due}"
                )
                item.setData(Qt.ItemDataRole.UserRole, task.id)
                self.list.addItem(item)

    def selected_id(self) -> int | None:
        item = self.list.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def create_task(self) -> None:
        dialog = TaskDialog(parent=self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            values = dialog.values()
            with self.database.create_session() as session:
                TaskRepository(session).create(**values)
            self.refresh()
        except (OSError, ValueError) as error:
            QMessageBox.critical(self, "Errore", str(error))

    def edit_task(self) -> None:
        task_id = self.selected_id()
        if task_id is None:
            return
        with self.database.create_session() as session:
            repository = TaskRepository(session)
            task = repository.get(task_id)
            if task is None:
                return
            dialog = TaskDialog(task, self)
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
            try:
                repository.update(task, **dialog.values())
            except (OSError, ValueError) as error:
                QMessageBox.critical(self, "Errore", str(error))
                return
        self.refresh()

    def complete_task(self) -> None:
        task_id = self.selected_id()
        if task_id is None:
            return
        with self.database.create_session() as session:
            repository = TaskRepository(session)
            task = repository.get(task_id)
            if task:
                repository.complete(task)
        self.refresh()

    def delete_task(self) -> None:
        task_id = self.selected_id()
        if task_id is None:
            return
        if QMessageBox.question(self, "Elimina attività", "Eliminare definitivamente questa attività?") != QMessageBox.StandardButton.Yes:
            return
        with self.database.create_session() as session:
            repository = TaskRepository(session)
            task = repository.get(task_id)
            if task:
                repository.delete(task)
        self.refresh()


class ReminderDialog(QDialog):
    def __init__(self, reminder=None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Promemoria")
        self.setMinimumWidth(460)
        layout = QFormLayout(self)
        self.title = QLineEdit(reminder.title if reminder else "")
        self.description = QPlainTextEdit(reminder.description if reminder else "")
        self.description.setFixedHeight(80)
        self.scheduled = QLineEdit(
            reminder.scheduled_at.strftime("%Y-%m-%d %H:%M") if reminder else datetime.now().strftime("%Y-%m-%d %H:%M")
        )
        layout.addRow("Titolo", self.title)
        layout.addRow("Descrizione", self.description)
        layout.addRow("Data e ora", self.scheduled)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def values(self) -> tuple[str, datetime, str]:
        try:
            scheduled = datetime.strptime(self.scheduled.text().strip(), "%Y-%m-%d %H:%M")
        except ValueError as error:
            raise ValueError("Data non valida: usa YYYY-MM-DD HH:MM") from error
        return self.title.text(), scheduled, self.description.toPlainText()


class ReminderPage(QWidget):
    def __init__(self, database: Database) -> None:
        super().__init__()
        self.database = database
        layout = QVBoxLayout(self)
        controls = QHBoxLayout()
        self.completed_filter = QComboBox()
        self.completed_filter.addItems(["Attivi", "Tutti"])
        add = QPushButton("Nuovo promemoria")
        add.clicked.connect(self.create)
        controls.addWidget(self.completed_filter)
        controls.addWidget(add)
        controls.addStretch()
        layout.addLayout(controls)
        self.list = QListWidget()
        layout.addWidget(self.list)
        actions = QHBoxLayout()
        edit = QPushButton("Modifica")
        complete = QPushButton("Completa")
        delete = QPushButton("Elimina")
        edit.clicked.connect(self.edit)
        complete.clicked.connect(self.complete)
        delete.clicked.connect(self.delete)
        actions.addWidget(edit)
        actions.addWidget(complete)
        actions.addWidget(delete)
        layout.addLayout(actions)
        self.completed_filter.currentTextChanged.connect(self.refresh)
        self.refresh()

    def refresh(self) -> None:
        self.list.clear()
        with self.database.create_session() as session:
            reminders = ReminderRepository(session).list(self.completed_filter.currentText() == "Tutti")
            if self.completed_filter.currentText() == "Attivi":
                reminders = [reminder for reminder in reminders if not reminder.is_completed]
            for reminder in reminders:
                status = "Completato" if reminder.is_completed else "Attivo"
                item = QListWidgetItem(
                    f"{reminder.title}\n{reminder.description or 'Nessuna descrizione'}\n"
                    f"{reminder.scheduled_at.strftime('%d/%m/%Y %H:%M')} • {status}"
                )
                item.setData(Qt.ItemDataRole.UserRole, reminder.id)
                self.list.addItem(item)

    def selected_id(self) -> int | None:
        item = self.list.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def create(self) -> None:
        dialog = ReminderDialog(parent=self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            title, scheduled, description = dialog.values()
            with self.database.create_session() as session:
                ReminderRepository(session).create(title, scheduled, description)
            self.refresh()
        except ValueError as error:
            QMessageBox.critical(self, "Errore", str(error))

    def edit(self) -> None:
        reminder_id = self.selected_id()
        if reminder_id is None:
            return
        with self.database.create_session() as session:
            repository = ReminderRepository(session)
            reminder = repository.get(reminder_id)
            if reminder is None:
                return
            dialog = ReminderDialog(reminder, self)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                try:
                    title, scheduled, description = dialog.values()
                    repository.update(reminder, title=title, scheduled_at=scheduled, description=description)
                except ValueError as error:
                    QMessageBox.critical(self, "Errore", str(error))
                    return
        self.refresh()

    def complete(self) -> None:
        reminder_id = self.selected_id()
        if reminder_id is None:
            return
        with self.database.create_session() as session:
            repository = ReminderRepository(session)
            reminder = repository.get(reminder_id)
            if reminder:
                repository.mark_completed(reminder)
        self.refresh()

    def delete(self) -> None:
        reminder_id = self.selected_id()
        if reminder_id is None:
            return
        if QMessageBox.question(self, "Elimina promemoria", "Eliminare definitivamente questo promemoria?") != QMessageBox.StandardButton.Yes:
            return
        with self.database.create_session() as session:
            repository = ReminderRepository(session)
            reminder = repository.get(reminder_id)
            if reminder:
                repository.delete(reminder)
        self.refresh()


class NotesPage(QWidget):
    def __init__(self, database: Database) -> None:
        super().__init__()
        self.database = database
        layout = QHBoxLayout(self)
        left = QWidget()
        left_layout = QVBoxLayout(left)
        left.setFixedWidth(300)
        search_layout = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Cerca note")
        new = QPushButton("Nuova")
        new.clicked.connect(self.create_note)
        search_layout.addWidget(self.search)
        search_layout.addWidget(new)
        left_layout.addLayout(search_layout)
        self.note_list = QListWidget()
        left_layout.addWidget(self.note_list)
        delete = QPushButton("Elimina")
        delete.clicked.connect(self.delete_note)
        left_layout.addWidget(delete)

        editor = QWidget()
        editor_layout = QVBoxLayout(editor)
        self.title = QLineEdit()
        self.title.setPlaceholderText("Titolo")
        font = QFont()
        font.setPointSize(16)
        font.setBold(True)
        self.title.setFont(font)
        self.content = QTextEdit()
        self.updated_label = QLabel()
        save = QPushButton("Salva modifiche")
        save.clicked.connect(self.save_note)
        editor_layout.addWidget(self.title)
        editor_layout.addWidget(self.updated_label)
        editor_layout.addWidget(self.content)
        editor_layout.addWidget(save)

        layout.addWidget(left)
        layout.addWidget(editor)
        self.search.textChanged.connect(self.refresh)
        self.note_list.currentItemChanged.connect(self.load_selected)
        self.selected_note_id: int | None = None
        self.refresh()

    def refresh(self) -> None:
        self.note_list.clear()
        with self.database.create_session() as session:
            notes = NoteRepository(session).list(self.search.text().strip())
            for note in notes:
                item = QListWidgetItem(note.title)
                item.setToolTip(note.updated_at.strftime("Modificata il %d/%m/%Y alle %H:%M"))
                item.setData(Qt.ItemDataRole.UserRole, note.id)
                self.note_list.addItem(item)

    def create_note(self) -> None:
        with self.database.create_session() as session:
            note = NoteRepository(session).create("Nota senza titolo")
            note_id = note.id
        self.refresh()
        for index in range(self.note_list.count()):
            item = self.note_list.item(index)
            if item.data(Qt.ItemDataRole.UserRole) == note_id:
                self.note_list.setCurrentItem(item)
                break

    def load_selected(self, item: QListWidgetItem | None) -> None:
        if item is None:
            self.selected_note_id = None
            self.title.clear()
            self.content.clear()
            self.updated_label.clear()
            return
        note_id = item.data(Qt.ItemDataRole.UserRole)
        self.selected_note_id = note_id
        with self.database.create_session() as session:
            note = NoteRepository(session).get(note_id)
            if note:
                self.title.setText(note.title)
                self.content.setPlainText(note.content)
                self.updated_label.setText(note.updated_at.strftime("Ultima modifica: %d/%m/%Y %H:%M"))

    def save_note(self) -> None:
        if self.selected_note_id is None:
            return
        try:
            with self.database.create_session() as session:
                repository = NoteRepository(session)
                note = repository.get(self.selected_note_id)
                if note:
                    repository.update(note, title=self.title.text(), content=self.content.toPlainText())
                    self.updated_label.setText(note.updated_at.strftime("Ultima modifica: %d/%m/%Y %H:%M"))
            self.refresh()
        except ValueError as error:
            QMessageBox.critical(self, "Errore", str(error))

    def delete_note(self) -> None:
        if self.selected_note_id is None:
            return
        if QMessageBox.question(self, "Elimina nota", "Eliminare definitivamente questa nota?") != QMessageBox.StandardButton.Yes:
            return
        with self.database.create_session() as session:
            repository = NoteRepository(session)
            note = repository.get(self.selected_note_id)
            if note:
                repository.delete(note)
        self.selected_note_id = None
        self.refresh()


class PersonalPage(QWidget):
    def __init__(self, database: Database) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        title = QLabel("Personale")
        title.setObjectName("Title")
        layout.addWidget(title)
        tabs = QTabWidget()
        tabs.addTab(TaskPage(database), "Attività")
        tabs.addTab(NotesPage(database), "Note")
        tabs.addTab(ReminderPage(database), "Promemoria")
        layout.addWidget(tabs)
