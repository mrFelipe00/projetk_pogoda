"""Schematy Pydantic dla zapisów pogodowych."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

RecordType = Literal["current", "historical", "forecast"]


class WeatherRecordBase(BaseModel):
    recorded_at: datetime
    record_type: RecordType = "current"
    temperature_c: float = Field(..., ge=-100.0, le=70.0)
    temp_min_c: float | None = Field(default=None, ge=-100.0, le=70.0)
    temp_max_c: float | None = Field(default=None, ge=-100.0, le=70.0)
    precipitation_mm: float = Field(default=0.0, ge=0.0)
    wind_speed_kmh: float = Field(default=0.0, ge=0.0)
    cloud_cover_pct: int = Field(default=0, ge=0, le=100)
    weather_code: int | None = Field(default=None, ge=0, le=99)

    @model_validator(mode="after")
    def validate_temp_range(self) -> "WeatherRecordBase":
        if (
            self.temp_min_c is not None
            and self.temp_max_c is not None
            and self.temp_min_c > self.temp_max_c
        ):
            raise ValueError("temp_min_c nie może być większe niż temp_max_c.")
        return self


class WeatherRecordCreate(WeatherRecordBase):
    """Dane wymagane do zapisania rekordu pogodowego."""

    location_id: int = Field(..., gt=0)


class WeatherRecordUpdate(BaseModel):
    """Częściowa aktualizacja rekordu pogodowego."""

    recorded_at: datetime | None = None
    record_type: RecordType | None = None
    temperature_c: float | None = Field(default=None, ge=-100.0, le=70.0)
    temp_min_c: float | None = Field(default=None, ge=-100.0, le=70.0)
    temp_max_c: float | None = Field(default=None, ge=-100.0, le=70.0)
    precipitation_mm: float | None = Field(default=None, ge=0.0)
    wind_speed_kmh: float | None = Field(default=None, ge=0.0)
    cloud_cover_pct: int | None = Field(default=None, ge=0, le=100)
    weather_code: int | None = Field(default=None, ge=0, le=99)

    @model_validator(mode="after")
    def validate_temp_range(self) -> "WeatherRecordUpdate":
        if (
            self.temp_min_c is not None
            and self.temp_max_c is not None
            and self.temp_min_c > self.temp_max_c
        ):
            raise ValueError("temp_min_c nie może być większe niż temp_max_c.")
        return self


class WeatherRecordResponse(WeatherRecordBase):
    """Odpowiedź API reprezentująca rekord pogodowy."""

    id: int
    location_id: int
    fetched_at: datetime

    model_config = ConfigDict(from_attributes=True)
