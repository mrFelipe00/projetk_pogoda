"""Schematy Pydantic dla aktywności i preferowanych warunków pogodowych."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ActivityBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=1000)
    min_temp_c: float = Field(..., ge=-60.0, le=60.0)
    max_temp_c: float = Field(..., ge=-60.0, le=60.0)
    max_precipitation_mm: float = Field(default=0.0, ge=0.0)
    max_wind_speed_kmh: float = Field(default=30.0, ge=0.0)
    max_cloud_cover_pct: int = Field(default=100, ge=0, le=100)

    @model_validator(mode="after")
    def validate_temp_range(self) -> "ActivityBase":
        if self.min_temp_c > self.max_temp_c:
            raise ValueError("min_temp_c nie może być większe niż max_temp_c.")
        return self


class ActivityCreate(ActivityBase):
    """Dane wymagane do utworzenia lub pełnej aktualizacji aktywności."""


class ActivityUpdate(BaseModel):
    """Częściowa aktualizacja aktywności."""

    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=1000)
    min_temp_c: float | None = Field(default=None, ge=-60.0, le=60.0)
    max_temp_c: float | None = Field(default=None, ge=-60.0, le=60.0)
    max_precipitation_mm: float | None = Field(default=None, ge=0.0)
    max_wind_speed_kmh: float | None = Field(default=None, ge=0.0)
    max_cloud_cover_pct: int | None = Field(default=None, ge=0, le=100)

    @model_validator(mode="after")
    def validate_temp_range(self) -> "ActivityUpdate":
        if (
            self.min_temp_c is not None
            and self.max_temp_c is not None
            and self.min_temp_c > self.max_temp_c
        ):
            raise ValueError("min_temp_c nie może być większe niż max_temp_c.")
        return self


class ActivityResponse(ActivityBase):
    """Odpowiedź API reprezentująca aktywność."""

    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
