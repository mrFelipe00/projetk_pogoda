"""Endpointy CRUD dla zapisanych raportów pogodowych."""

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.location import Location
from app.models.weather_report import WeatherReport
from app.schemas.weather_report import WeatherReportCreate, WeatherReportResponse

router = APIRouter(prefix="/api/reports", tags=["Weather Reports"])


@router.get("", response_model=list[WeatherReportResponse])
def list_reports(
    location_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
) -> list[WeatherReport]:
    """Zwraca listę zapisanych raportów pogodowych."""
    stmt = select(WeatherReport)
    if location_id is not None:
        stmt = stmt.where(WeatherReport.location_id == location_id)
    stmt = stmt.order_by(WeatherReport.created_at.desc())
    return list(db.scalars(stmt).all())


@router.post("", response_model=WeatherReportResponse, status_code=status.HTTP_201_CREATED)
def create_report(
    payload: WeatherReportCreate,
    db: Session = Depends(get_db),
) -> WeatherReport:
    """Zapisuje nowy raport pogodowy dla istniejącej lokalizacji."""
    if not db.get(Location, payload.location_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Nie znaleziono lokalizacji o id={payload.location_id}.",
        )
    report = WeatherReport(**payload.model_dump())
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


@router.get("/{report_id}", response_model=WeatherReportResponse)
def get_report(
    report_id: int,
    db: Session = Depends(get_db),
) -> WeatherReport:
    """Zwraca szczegóły wybranego raportu pogodowego."""
    report = db.get(WeatherReport, report_id)
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Nie znaleziono raportu o id={report_id}.",
        )
    return report


@router.delete("/{report_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_report(
    report_id: int,
    db: Session = Depends(get_db),
) -> Response:
    """Usuwa raport pogodowy."""
    report = db.get(WeatherReport, report_id)
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Nie znaleziono raportu o id={report_id}.",
        )
    db.delete(report)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
