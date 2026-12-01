from datetime import datetime, timedelta

from jarvis.database.connection import Database
from jarvis.database.repositories.calendar_repository import CalendarRepository
from jarvis.database.repositories.note_repository import NoteRepository
from jarvis.database.repositories.reminder_repository import ReminderRepository
from jarvis.database.repositories.task_repository import TaskRepository


def test_database_persists_across_reopened_connection(tmp_path):
    path = tmp_path / "jarvis.sqlite3"
    first = Database(path)
    with first.create_session() as session:
        NoteRepository(session).create("Persistenza", "Contenuto salvato")
    first.dispose()

    second = Database(path)
    with second.create_session() as session:
        notes = NoteRepository(session).list()
        assert [note.title for note in notes] == ["Persistenza"]
    second.dispose()


def test_task_crud_filters_and_complete(tmp_path):
    database = Database(tmp_path / "tasks.sqlite3")
    with database.create_session() as session:
        repository = TaskRepository(session)
        task = repository.create("Preparare relazione", "Descrizione", "Alta")
        assert repository.get(task.id) is not None
        repository.update(task, title="Relazione pronta", status="In corso")
        assert repository.get(task.id).title == "Relazione pronta"
        repository.complete(task)
        assert repository.get(task.id).status == "Completata"
        assert len(repository.list(status="Completate", search="relazione")) == 1
        repository.delete(task)
        assert repository.get(task.id) is None


def test_note_crud_search(tmp_path):
    database = Database(tmp_path / "notes.sqlite3")
    with database.create_session() as session:
        repository = NoteRepository(session)
        note = repository.create("Spesa", "Latte e pane")
        assert repository.update(note, content="Latte, pane e mele").content == "Latte, pane e mele"
        assert len(repository.list("mele")) == 1
        repository.delete(note)
        assert repository.get(note.id) is None


def test_reminder_due_is_notified_only_once(tmp_path):
    database = Database(tmp_path / "reminders.sqlite3")
    now = datetime.now()
    with database.create_session() as session:
        repository = ReminderRepository(session)
        reminder = repository.create("Riunione", now - timedelta(minutes=5))
        assert len(repository.due(now)) == 1
        repository.mark_notified(reminder, now)
        assert repository.due(now) == []
        repository.mark_completed(reminder)
        assert repository.get(reminder.id).is_completed


def test_calendar_validation_and_crud(tmp_path):
    database = Database(tmp_path / "calendar.sqlite3")
    start = datetime.now().replace(second=0, microsecond=0)
    end = start + timedelta(hours=1)
    with database.create_session() as session:
        repository = CalendarRepository(session)
        try:
            repository.create("Errore", end, start)
            assert False, "Eventi con fine precedente devono essere rifiutati"
        except ValueError:
            pass
        event = repository.create("Dentista", start, end, location="Studio")
        repository.update(event, title="Visita dentista")
        assert repository.get(event.id).title == "Visita dentista"
        assert len(repository.list_between(start - timedelta(hours=1), end + timedelta(hours=1))) == 1
        repository.delete(event)
        assert repository.get(event.id) is None
