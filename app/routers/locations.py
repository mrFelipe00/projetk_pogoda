"""Endpointy CRUD dla zapisanych lokalizacji."""

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.location import Location
from app.schemas.location import LocationCreate, LocationResponse, LocationUpdate

router = APIRouter(prefix="/api/locations", tags=["Locations"])


@router.get("", response_model=list[LocationResponse])
def list_locations(
    search: str | None = Query(default=None, min_length=1, max_length=100),
    country: str | None = Query(default=None, min_length=1, max_length=100),
    is_favorite: bool | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[Location]:
    """Zwraca listę zapisanych lokalizacji z opcjonalnym wyszukiwaniem i filtrowaniem."""
    stmt = select(Location)
    if search:
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                Location.name.ilike(pattern),
                Location.country.ilike(pattern),
                Location.admin1.ilike(pattern),
            )
        )
    if country:
        stmt = stmt.where(Location.country.ilike(f"%{country.strip()}%"))
    if is_favorite is not None:
        stmt = stmt.where(Location.is_favorite == is_favorite)
    stmt = stmt.order_by(Location.id)
    return list(db.scalars(stmt).all())


@router.post("", response_model=LocationResponse, status_code=status.HTTP_201_CREATED)
def create_location(
    payload: LocationCreate,
    db: Session = Depends(get_db),
) -> Location:
    """Dodaje nową lokalizację do bazy danych."""
    location = Location(**payload.model_dump())
    db.add(location)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Lokalizacja o podanych współrzędnych już istnieje.",
        )
    db.refresh(location)
    return location


@router.get("/{location_id}", response_model=LocationResponse)
def get_location(
    location_id: int,
    db: Session = Depends(get_db),
) -> Location:
    """Zwraca szczegóły wybranej lokalizacji."""
    location = db.get(Location, location_id)
    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Nie znaleziono lokalizacji o id={location_id}.",
        )
    return location


@router.patch("/{location_id}", response_model=LocationResponse)
def update_location(
    location_id: int,
    payload: LocationUpdate,
    db: Session = Depends(get_db),
) -> Location:
    """Częściowo aktualizuje zapisaną lokalizację."""
    location = db.get(Location, location_id)
    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Nie znaleziono lokalizacji o id={location_id}.",
        )

    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(location, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Lokalizacja o podanych współrzędnych już istnieje.",
        )
    db.refresh(location)
    return location


@router.delete("/{location_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_location(
    location_id: int,
    db: Session = Depends(get_db),
) -> Response:
    """Usuwa lokalizację oraz kaskadowo powiązane rekordy pogodowe i raporty."""
    location = db.get(Location, location_id)
    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Nie znaleziono lokalizacji o id={location_id}.",
        )
    db.delete(location)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
