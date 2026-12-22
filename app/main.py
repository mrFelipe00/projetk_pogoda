"""Punkt wejścia aplikacji FastAPI WeatherWise."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import APP_DESCRIPTION, APP_NAME, APP_STAGE, APP_VERSION
from app.database import init_db
from app.routers.activities import router as activities_router
from app.routers.health import router as health_router
from app.routers.locations import router as locations_router
from app.routers.reports import router as reports_router
from app.routers.weather import router as weather_router
from app.routers.weather_records import router as weather_records_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Inicjalizuje tabele w bazie danych przy starcie aplikacji."""
    init_db()
    yield


app = FastAPI(
    title=f"{APP_NAME} API",
    description=APP_DESCRIPTION,
    version=APP_VERSION,
    lifespan=lifespan,
)

app.include_router(health_router)
app.include_router(weather_router)
app.include_router(locations_router)
app.include_router(weather_records_router)
app.include_router(activities_router)
app.include_router(reports_router)


@app.get("/", tags=["System"])
def read_root() -> dict[str, str]:
    """Podstawowy endpoint informacyjny API."""
    return {
        "app": APP_NAME,
        "version": APP_VERSION,
        "stage": APP_STAGE,
        "docs": "/docs",
        "health": "/api/health",
    }