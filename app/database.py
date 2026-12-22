"""Konfiguracja połączenia z bazą danych SQLite i sesji SQLAlchemy."""

from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import DATABASE_URL

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)

if DATABASE_URL.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, _connection_record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Klasa bazowa dla modeli ORM SQLAlchemy."""


def get_db() -> Generator[Session, None, None]:
    """Zależność FastAPI dostarczająca sesję bazy danych na czas obsługi żądania."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Rejestruje modele ORM i tworzy tabele w bazie danych, jeśli nie istnieją."""
    import app.models  # noqa: F401

    Base.metadata.create_all(bind=engine)
