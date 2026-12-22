"""Endpointy CRUD dla zapisanych rekordów pogodowych."""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.location import Location
from app.models.weather_record import WeatherRecord
from app.schemas.weather_record import (
    RecordType,
    WeatherRecordCreate,
    WeatherRecordResponse,
    WeatherRecordUpdate,
)

router = APIRouter(prefix="/api/weather-records", tags=["Weather Records"])


@router.get("", response_model=list[WeatherRecordResponse])
def list_weather_records(
    location_id: int | None = Query(default=None, gt=0),
    record_type: RecordType | None = Query(default=None),
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> list[WeatherRecord]:
    """Zwraca zapisane rekordy pogodowe z opcjonalnym filtrowaniem."""
    stmt = select(WeatherRecord)
    if location_id is not None:
        stmt = stmt.where(WeatherRecord.location_id == location_id)
    if record_type is not None:
        stmt = stmt.where(WeatherRecord.record_type == record_type)
    if date_from is not None:
        stmt = stmt.where(WeatherRecord.recorded_at >= date_from)
    if date_to is not None:
        stmt = stmt.where(WeatherRecord.recorded_at <= date_to)
    stmt = stmt.order_by(WeatherRecord.recorded_at.desc()).limit(limit)
    return list(db.scalars(stmt).all())


@router.post("", response_model=WeatherRecordResponse, status_code=status.HTTP_201_CREATED)
def create_weather_record(
    payload: WeatherRecordCreate,
    db: Session = Depends(get_db),
) -> WeatherRecord:
    """Zapisuje nowy rekord pogodowy dla istniejącej lokalizacji."""
    if not db.get(Location, payload.location_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Nie znaleziono lokalizacji o id={payload.location_id}.",
        )
    record = WeatherRecord(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/{record_id}", response_model=WeatherRecordResponse)
def get_weather_record(
    record_id: int,
    db: Session = Depends(get_db),
) -> WeatherRecord:
    """Zwraca szczegóły pojedynczego rekordu pogodowego."""
    record = db.get(WeatherRecord, record_id)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Nie znaleziono rekordu pogodowego o id={record_id}.",
        )
    return record


@router.patch("/{record_id}", response_model=WeatherRecordResponse)
def update_weather_record(
    record_id: int,
    payload: WeatherRecordUpdate,
    db: Session = Depends(get_db),
) -> WeatherRecord:
    """Częściowo aktualizuje zapisany rekord pogodowy."""
    record = db.get(WeatherRecord, record_id)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Nie znaleziono rekordu pogodowego o id={record_id}.",
        )

    updates = payload.model_dump(exclude_unset=True)
    new_min = updates.get("temp_min_c", record.temp_min_c)
    new_max = updates.get("temp_max_c", record.temp_max_c)
    if new_min is not None and new_max is not None and new_min > new_max:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="temp_min_c nie może być większe niż temp_max_c.",
        )

    for field, value in updates.items():
        setattr(record, field, value)

    db.commit()
    db.refresh(record)
    return record


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_weather_record(
    record_id: int,
    db: Session = Depends(get_db),
) -> Response:
    """Usuwa rekord pogodowy."""
    record = db.get(WeatherRecord, record_id)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Nie znaleziono rekordu pogodowego o id={record_id}.",
        )
    db.delete(record)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
