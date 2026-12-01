from sqlalchemy import case, select
from sqlalchemy.orm import Session

from jarvis.database.models import Task, TaskStatus


class TaskRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, title: str, description: str = "", priority: str = "Media", status: str = "Da iniziare", due_date=None) -> Task:
        if not title.strip():
            raise ValueError("Il titolo dell'attività è obbligatorio")
        task = Task(title=title.strip(), description=description.strip(), priority=priority, status=status, due_date=due_date)
        self.session.add(task)
        self.session.commit()
        return task

    def get(self, task_id: int) -> Task | None:
        return self.session.get(Task, task_id)

    def list(self, *, search: str = "", status: str = "Tutti", sort_by: str = "Scadenza") -> list[Task]:
        statement = select(Task)
        if search:
            statement = statement.where(Task.title.ilike(f"%{search}%"))
        if status == "Non completate":
            statement = statement.where(Task.status != TaskStatus.COMPLETED.value)
        elif status == "Completate":
            statement = statement.where(Task.status == TaskStatus.COMPLETED.value)

        if sort_by == "Priorità":
            statement = statement.order_by(
                case(
                    (Task.priority == "Alta", 3),
                    (Task.priority == "Media", 2),
                    (Task.priority == "Bassa", 1),
                    else_=0,
                ).desc(),
                Task.due_date.asc().nullslast(),
            )
        else:
            statement = statement.order_by(Task.due_date.asc().nullslast(), Task.created_at.desc())
        return list(self.session.scalars(statement))

    def update(self, task: Task, **changes) -> Task:
        if "title" in changes and not str(changes["title"]).strip():
            raise ValueError("Il titolo dell'attività è obbligatorio")
        for field, value in changes.items():
            if hasattr(task, field):
                setattr(task, field, value.strip() if isinstance(value, str) and field == "title" else value)
        self.session.commit()
        self.session.refresh(task)
        return task

    def complete(self, task: Task) -> Task:
        task.status = TaskStatus.COMPLETED.value
        self.session.commit()
        return task

    def delete(self, task: Task) -> None:
        self.session.delete(task)
        self.session.commit()
