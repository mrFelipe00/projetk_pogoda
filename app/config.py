"""Podstawowa konfiguracja i stałe aplikacji WeatherWise."""

APP_NAME = "WeatherWise"
APP_VERSION = "0.1.0"
APP_STAGE = "Etap 3 - podstawowe funkcjonalności"
APP_DESCRIPTION = "Aplikacja webowa do analizy pogody i planowania aktywności."

DATABASE_URL = "sqlite:///./weatherwise.db"

OPEN_METEO_GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
OPEN_METEO_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
OPEN_METEO_ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"