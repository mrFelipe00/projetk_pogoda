"""Schematy Pydantic dla zapisanych raportów pogodowych."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class WeatherReportBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=150)
    date_from: date
    date_to: date
    avg_temp_c: float
    min_temp_c: float
    max_temp_c: float
    total_precipitation_mm: float = Field(..., ge=0.0)
    avg_wind_speed_kmh: float = Field(..., ge=0.0)
    avg_cloud_cover_pct: float = Field(..., ge=0.0, le=100.0)
    summary_text: str = Field(..., min_length=1)

    @model_validator(mode="after")
    def validate_ranges(self) -> "WeatherReportBase":
        if self.date_from > self.date_to:
            raise ValueError("date_from nie może być późniejsze niż date_to.")
        if self.min_temp_c > self.max_temp_c:
            raise ValueError("min_temp_c nie może być większe niż max_temp_c.")
        return self


class WeatherReportCreate(WeatherReportBase):
    """Dane wymagane do zapisania raportu pogodowego."""

    location_id: int = Field(..., gt=0)


class WeatherReportResponse(WeatherReportCreate):
    """Odpowiedź API reprezentująca zapisany raport pogodowy."""

    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
