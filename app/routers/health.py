"""Router systemowy do sprawdzania dostępności API."""

from fastapi import APIRouter

from app.config import APP_NAME, APP_STAGE, APP_VERSION

router = APIRouter(prefix="/api", tags=["System"])


@router.get("/health")
def health_check() -> dict[str, str]:
    """Zwraca podstawowy status działania backendu."""
    return {
        "status": "ok",
        "app": APP_NAME,
        "version": APP_VERSION,
        "stage": APP_STAGE,
    }
