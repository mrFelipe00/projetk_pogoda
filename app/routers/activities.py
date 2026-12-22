"""Endpointy CRUD dla aktywności i preferowanych warunków pogodowych."""

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.activity import Activity
from app.schemas.activity import ActivityCreate, ActivityResponse, ActivityUpdate

router = APIRouter(prefix="/api/activities", tags=["Activities"])


@router.get("", response_model=list[ActivityResponse])
def list_activities(
    search: str | None = Query(default=None, min_length=1, max_length=100),
    db: Session = Depends(get_db),
) -> list[Activity]:
    """Zwraca listę zdefiniowanych aktywności z opcjonalnym wyszukiwaniem."""
    stmt = select(Activity)
    if search:
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                Activity.name.ilike(pattern),
                Activity.description.ilike(pattern),
            )
        )
    stmt = stmt.order_by(Activity.name)
    return list(db.scalars(stmt).all())


@router.post("", response_model=ActivityResponse, status_code=status.HTTP_201_CREATED)
def create_activity(
    payload: ActivityCreate,
    db: Session = Depends(get_db),
) -> Activity:
    """Dodaje nową aktywność wraz z preferowanymi progami pogodowymi."""
    activity = Activity(**payload.model_dump())
    db.add(activity)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Aktywność o tej nazwie już istnieje.",
        )
    db.refresh(activity)
    return activity


@router.get("/{activity_id}", response_model=ActivityResponse)
def get_activity(
    activity_id: int,
    db: Session = Depends(get_db),
) -> Activity:
    """Zwraca szczegóły wybranej aktywności."""
    activity = db.get(Activity, activity_id)
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Nie znaleziono aktywności o id={activity_id}.",
        )
    return activity


@router.put("/{activity_id}", response_model=ActivityResponse)
def replace_activity(
    activity_id: int,
    payload: ActivityCreate,
    db: Session = Depends(get_db),
) -> Activity:
    """Pełna aktualizacja istniejącej aktywności."""
    activity = db.get(Activity, activity_id)
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Nie znaleziono aktywności o id={activity_id}.",
        )

    for field, value in payload.model_dump().items():
        setattr(activity, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Aktywność o tej nazwie już istnieje.",
        )
    db.refresh(activity)
    return activity


@router.patch("/{activity_id}", response_model=ActivityResponse)
def update_activity(
    activity_id: int,
    payload: ActivityUpdate,
    db: Session = Depends(get_db),
) -> Activity:
    """Częściowa aktualizacja istniejącej aktywności."""
    activity = db.get(Activity, activity_id)
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Nie znaleziono aktywności o id={activity_id}.",
        )

    updates = payload.model_dump(exclude_unset=True)
    new_min = updates.get("min_temp_c", activity.min_temp_c)
    new_max = updates.get("max_temp_c", activity.max_temp_c)
    if new_min > new_max:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="min_temp_c nie może być większe niż max_temp_c.",
        )

    for field, value in updates.items():
        setattr(activity, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Aktywność o tej nazwie już istnieje.",
        )
    db.refresh(activity)
    return activity


@router.delete("/{activity_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_activity(
    activity_id: int,
    db: Session = Depends(get_db),
) -> Response:
    """Usuwa aktywność."""
    activity = db.get(Activity, activity_id)
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Nie znaleziono aktywności o id={activity_id}.",
        )
    db.delete(activity)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
