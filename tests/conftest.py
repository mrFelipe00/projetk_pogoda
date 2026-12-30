"""Wspólne fixture'y pytest dla testów API WeatherWise (izolowana baza SQLite)."""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401
from app.database import Base, get_db
from app.main import app


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    """Tworzy czystą bazę SQLite w pamięci z włączonym PRAGMA foreign_keys=ON dla każdego testu."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, _connection_record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def client(
    db_session: Session,
    monkeypatch: pytest.MonkeyPatch,
) -> Generator[TestClient, None, None]:
    """Klient HTTP FastAPI podpięty do izolowanej sesji bazy danych."""

    def _override_get_db() -> Generator[Session, None, None]:
        yield db_session

    monkeypatch.setattr("app.main.init_db", lambda: None)
    app.dependency_overrides[get_db] = _override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture()
def sample_location_payload() -> dict:
    """Przykładowy poprawny payload lokalizacji."""
    return {
        "name": "Warszawa",
        "country": "Polska",
        "admin1": "Mazowieckie",
        "latitude": 52.2297,
        "longitude": 21.0122,
        "timezone": "Europe/Warsaw",
        "is_favorite": True,
        "notes": "Stolica Polski",
    }


@pytest.fixture()
def created_location(client: TestClient, sample_location_payload: dict) -> dict:
    """Tworzy i zwraca zapisaną lokalizację w testowej bazie danych."""
    response = client.post("/api/locations", json=sample_location_payload)
    assert response.status_code == 201
    return response.json()
