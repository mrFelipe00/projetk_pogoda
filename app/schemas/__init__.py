"""Pakiet schematów walidacji Pydantic aplikacji WeatherWise."""

from app.schemas.activity import ActivityCreate, ActivityResponse, ActivityUpdate
from app.schemas.location import LocationCreate, LocationResponse, LocationUpdate
from app.schemas.weather_record import (
    RecordType,
    WeatherRecordCreate,
    WeatherRecordResponse,
    WeatherRecordUpdate,
)
from app.schemas.weather_report import WeatherReportCreate, WeatherReportResponse

__all__ = [
    "ActivityCreate",
    "ActivityResponse",
    "ActivityUpdate",
    "LocationCreate",
    "LocationResponse",
    "LocationUpdate",
    "RecordType",
    "WeatherRecordCreate",
    "WeatherRecordResponse",
    "WeatherRecordUpdate",
    "WeatherReportCreate",
    "WeatherReportResponse",
]
