"""Podstawowa konfiguracja i stałe aplikacji WeatherWise (Etap 1)."""

APP_NAME = "WeatherWise"
APP_VERSION = "0.1.0"
APP_STAGE = "Etap 1 - szkielet aplikacji"
APP_DESCRIPTION = (
    "Aplikacja webowa do analizy pogody i planowania aktywności "
    "(Programowanie aplikacji webowych w Pythonie — Temat 4)."
)

# Docelowa ścieżka bazy SQLite (konfiguracja silnika w Etapie 2)
DATABASE_URL = "sqlite:///./weatherwise.db"

# Zewnętrzne API pogodowe (Open-Meteo — bez klucza API)
OPEN_METEO_GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
OPEN_METEO_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
OPEN_METEO_ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
