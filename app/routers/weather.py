from fastapi import APIRouter, Query

from app.schemas.weather import (
    CurrentWeatherResponse,
    ForecastResponse,
    LocationSearchResult,
)
from app.services.weather_service import (
    get_current_weather,
    get_weather_forecast,
    search_locations,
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