from __future__ import annotations

import os
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from jarvis.database.models import Base


class Database:
    def __init__(self, database_path: Path | str | None = None) -> None:
        if database_path is None:
            base_dir = Path(os.getenv("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "JARVIS"
            database_path = base_dir / "jarvis.sqlite3"
        else:
            database_path = Path(database_path)

        if str(database_path) != ":memory:":
            database_path.parent.mkdir(parents=True, exist_ok=True)

        url = "sqlite:///:memory:" if str(database_path) == ":memory:" else f"sqlite:///{database_path}"
        self.path = Path(database_path) if str(database_path) != ":memory:" else None
        self.engine: Engine = create_engine(
            url,
            connect_args={"check_same_thread": False},
            echo=False,
        )
        self.session_factory = sessionmaker(
            bind=self.engine,
            class_=Session,
            expire_on_commit=False,
        )
        self.initialize()

    def initialize(self) -> None:
        Base.metadata.create_all(self.engine)
        with self.engine.begin() as connection:
            connection.execute(text(
                "CREATE TABLE IF NOT EXISTS schema_migrations "
                "(version INTEGER PRIMARY KEY, applied_at DATETIME NOT NULL)"
            ))
            connection.execute(text(
                "INSERT OR IGNORE INTO schema_migrations (version, applied_at) "
                "VALUES (1, CURRENT_TIMESTAMP)"
            ))

    def create_session(self) -> Session:
        return self.session_factory()

    def dispose(self) -> None:
        self.engine.dispose()
