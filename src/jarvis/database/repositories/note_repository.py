from sqlalchemy import select
from sqlalchemy.orm import Session

from jarvis.database.models import Note


class NoteRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, title: str, content: str = "") -> Note:
        if not title.strip():
            raise ValueError("Il titolo della nota è obbligatorio")
        note = Note(title=title.strip(), content=content)
        self.session.add(note)
        self.session.commit()
        return note

    def get(self, note_id: int) -> Note | None:
        return self.session.get(Note, note_id)

    def list(self, search: str = "") -> list[Note]:
        statement = select(Note)
        if search:
            statement = statement.where(Note.title.ilike(f"%{search}%") | Note.content.ilike(f"%{search}%"))
        statement = statement.order_by(Note.updated_at.desc())
        return list(self.session.scalars(statement))

    def update(self, note: Note, *, title: str | None = None, content: str | None = None) -> Note:
        if title is not None:
            if not title.strip():
                raise ValueError("Il titolo della nota è obbligatorio")
            note.title = title.strip()
        if content is not None:
            note.content = content
        self.session.commit()
        self.session.refresh(note)
        return note

    def delete(self, note: Note) -> None:
        self.session.delete(note)
        self.session.commit()
