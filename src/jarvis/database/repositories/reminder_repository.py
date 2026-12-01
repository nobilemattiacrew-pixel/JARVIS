from datetime import datetime
from sqlalchemy import select
from sqlalchemy.orm import Session

from jarvis.database.models import Reminder


class ReminderRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, title: str, scheduled_at: datetime, description: str = "") -> Reminder:
        if not title.strip():
            raise ValueError("Il titolo del promemoria è obbligatorio")
        reminder = Reminder(title=title.strip(), description=description.strip(), scheduled_at=scheduled_at)
        self.session.add(reminder)
        self.session.commit()
        return reminder

    def get(self, reminder_id: int) -> Reminder | None:
        return self.session.get(Reminder, reminder_id)

    def list(self, include_completed: bool = True) -> list[Reminder]:
        statement = select(Reminder)
        if not include_completed:
            statement = statement.where(Reminder.is_completed.is_(False))
        statement = statement.order_by(Reminder.scheduled_at.asc())
        return list(self.session.scalars(statement))

    def due(self, now: datetime | None = None) -> list[Reminder]:
        now = now or datetime.now()
        statement = select(Reminder).where(
            Reminder.is_completed.is_(False),
            Reminder.notified_at.is_(None),
            Reminder.scheduled_at <= now,
        ).order_by(Reminder.scheduled_at.asc())
        return list(self.session.scalars(statement))

    def update(self, reminder: Reminder, **changes) -> Reminder:
        if "title" in changes and not str(changes["title"]).strip():
            raise ValueError("Il titolo del promemoria è obbligatorio")
        for field, value in changes.items():
            if hasattr(reminder, field):
                setattr(reminder, field, value.strip() if isinstance(value, str) and field == "title" else value)
        self.session.commit()
        self.session.refresh(reminder)
        return reminder

    def mark_completed(self, reminder: Reminder) -> Reminder:
        reminder.is_completed = True
        self.session.commit()
        return reminder

    def mark_notified(self, reminder: Reminder, now: datetime | None = None) -> Reminder:
        reminder.notified_at = now or datetime.now()
        self.session.commit()
        return reminder

    def delete(self, reminder: Reminder) -> None:
        self.session.delete(reminder)
        self.session.commit()
