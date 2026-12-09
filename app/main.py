"""Punkt wejścia aplikacji FastAPI WeatherWise (szkielet — Etap 1)."""

from fastapi import FastAPI

from app.config import APP_DESCRIPTION, APP_NAME, APP_STAGE, APP_VERSION
from app.routers.health import router as health_router

app = FastAPI(
    title=f"{APP_NAME} API",
    description=APP_DESCRIPTION,
    version=APP_VERSION,
)

app.include_router(health_router)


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
