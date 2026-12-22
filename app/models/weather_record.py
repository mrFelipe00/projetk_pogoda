"""Model ORM pomiarów i zapisów pogodowych."""

from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.location import Location


class WeatherRecord(Base):
    """Pojedynczy zapis danych pogodowych (bieżący, historyczny lub prognoza)."""

    __tablename__ = "weather_records"
    __table_args__ = (
        Index("ix_weather_records_loc_rec_type", "location_id", "recorded_at", "record_type"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    location_id: Mapped[int] = mapped_column(
        ForeignKey("locations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
    )
    record_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="current",
        index=True,
    )
    temperature_c: Mapped[float] = mapped_column(Float, nullable=False)
    temp_min_c: Mapped[float | None] = mapped_column(Float, nullable=True)
    temp_max_c: Mapped[float | None] = mapped_column(Float, nullable=True)
    precipitation_mm: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    wind_speed_kmh: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    cloud_cover_pct: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    weather_code: Mapped[int | None] = mapped_column(Integer, nullable=True)
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    location: Mapped["Location"] = relationship(back_populates="weather_records")
