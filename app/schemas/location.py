"""Schematy Pydantic dla zapisanych lokalizacji."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LocationBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    country: str = Field(..., min_length=1, max_length=100)
    admin1: str | None = Field(default=None, max_length=100)
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    timezone: str = Field(default="auto", min_length=1, max_length=64)
    is_favorite: bool = True
    notes: str | None = Field(default=None, max_length=1000)


class LocationCreate(LocationBase):
    """Dane wymagane do utworzenia lokalizacji."""


class LocationUpdate(BaseModel):
    """Częściowa aktualizacja lokalizacji."""

    name: str | None = Field(default=None, min_length=1, max_length=100)
    country: str | None = Field(default=None, min_length=1, max_length=100)
    admin1: str | None = Field(default=None, max_length=100)
    latitude: float | None = Field(default=None, ge=-90.0, le=90.0)
    longitude: float | None = Field(default=None, ge=-180.0, le=180.0)
    timezone: str | None = Field(default=None, min_length=1, max_length=64)
    is_favorite: bool | None = None
    notes: str | None = Field(default=None, max_length=1000)


class LocationResponse(LocationBase):
    """Odpowiedź API reprezentująca zapisaną lokalizację."""

    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
