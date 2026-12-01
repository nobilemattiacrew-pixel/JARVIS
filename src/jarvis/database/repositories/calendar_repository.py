from datetime import datetime
from sqlalchemy import select
from sqlalchemy.orm import Session

from jarvis.database.models import CalendarEvent


class CalendarRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, title: str, start_datetime: datetime, end_datetime: datetime,
               description: str = "", location: str = "", category: str = "Generale") -> CalendarEvent:
        if not title.strip():
            raise ValueError("Il titolo dell'appuntamento è obbligatorio")
        if end_datetime < start_datetime:
            raise ValueError("L'orario di fine non può precedere l'orario di inizio")
        event = CalendarEvent(
            title=title.strip(),
            description=description.strip(),
            start_datetime=start_datetime,
            end_datetime=end_datetime,
            location=location.strip(),
            category=category,
        )
        self.session.add(event)
        self.session.commit()
        return event

    def get(self, event_id: int) -> CalendarEvent | None:
        return self.session.get(CalendarEvent, event_id)

    def list(self) -> list[CalendarEvent]:
        statement = select(CalendarEvent).order_by(CalendarEvent.start_datetime.asc())
        return list(self.session.scalars(statement))

    def list_between(self, start: datetime, end: datetime) -> list[CalendarEvent]:
        statement = select(CalendarEvent).where(
            CalendarEvent.start_datetime >= start,
            CalendarEvent.start_datetime < end,
        ).order_by(CalendarEvent.start_datetime.asc())
        return list(self.session.scalars(statement))

    def update(self, event: CalendarEvent, **changes) -> CalendarEvent:
        start = changes.get("start_datetime", event.start_datetime)
        end = changes.get("end_datetime", event.end_datetime)
        if end < start:
            raise ValueError("L'orario di fine non può precedere l'orario di inizio")
        if "title" in changes and not str(changes["title"]).strip():
            raise ValueError("Il titolo dell'appuntamento è obbligatorio")
        for field, value in changes.items():
            if hasattr(event, field):
                setattr(event, field, value.strip() if isinstance(value, str) and field == "title" else value)
        self.session.commit()
        self.session.refresh(event)
        return event

    def delete(self, event: CalendarEvent) -> None:
        self.session.delete(event)
        self.session.commit()
