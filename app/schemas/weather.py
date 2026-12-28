from datetime import date, datetime
from pydantic import BaseModel, Field


class LocationSearchResult(BaseModel):
    name: str
    country: str = ""
    admin1: str | None = None
    latitude: float
    longitude: float
    timezone: str = "auto"


class CurrentWeatherResponse(BaseModel):
    latitude: float
    longitude: float
    recorded_at: datetime
    record_type: str = "current"
    temperature_c: float
    precipitation_mm: float = Field(default=0.0, ge=0.0)
    wind_speed_kmh: float = Field(default=0.0, ge=0.0)
    cloud_cover_pct: int = Field(default=0, ge=0, le=100)
    weather_code: int | None = None


class DailyForecastItem(BaseModel):
    date: date
    temp_min_c: float
    temp_max_c: float
    precipitation_mm: float = Field(default=0.0, ge=0.0)
    wind_speed_kmh: float = Field(default=0.0, ge=0.0)
    weather_code: int | None = None


class ForecastResponse(BaseModel):
    latitude: float
    longitude: float
    days: list[DailyForecastItem]

class LocationWeatherComparisonItem(BaseModel):
    location_id: int
    name: str
    country: str
    weather: CurrentWeatherResponse


class WeatherComparisonResponse(BaseModel):
    locations: list[LocationWeatherComparisonItem]
    warmest_location: str
    coldest_location: str
    windiest_location: str
    temperature_diff_c: float