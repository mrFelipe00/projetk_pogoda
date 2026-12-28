from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.weather import (
    CurrentWeatherResponse,
    ForecastResponse,
    LocationSearchResult,
    WeatherComparisonResponse,
)
from app.schemas.weather_record import WeatherRecordResponse
from app.services.weather_service import (
    compare_locations_weather,
    get_current_weather,
    get_weather_forecast,
    search_locations,
    sync_current_weather,
)
router = APIRouter(prefix="/api/weather", tags=["Weather"])


@router.get("/search", response_model=list[LocationSearchResult])
async def search_weather_locations(
    query: str = Query(..., min_length=2, max_length=100),
    count: int = Query(default=5, ge=1, le=20),
):
    return await search_locations(query=query, count=count)


@router.get("/current", response_model=CurrentWeatherResponse)
async def current_weather(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
):
    return await get_current_weather(lat=lat, lon=lon)


@router.get("/forecast", response_model=ForecastResponse)
async def weather_forecast(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    days: int = Query(default=7, ge=1, le=16),
):
    return await get_weather_forecast(lat=lat, lon=lon, days=days)

@router.post(
    "/locations/{location_id}/sync",
    response_model=WeatherRecordResponse,
    status_code=201,
)
async def sync_location_weather(
    location_id: int,
    db: Session = Depends(get_db),
):
    return await sync_current_weather(location_id=location_id, db=db)

@router.get("/compare", response_model=WeatherComparisonResponse)
async def compare_weather(
    location_ids: list[int] = Query(
        ...,
        min_length=2,
        max_length=10,
        description="Lista ID zapisanych lokalizacji do porównania (od 2 do 10).",
    ),
    db: Session = Depends(get_db),
):
    return await compare_locations_weather(location_ids=location_ids, db=db)