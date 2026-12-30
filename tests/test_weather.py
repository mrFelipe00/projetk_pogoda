from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200


def test_weather_search_too_short():
    response = client.get("/api/weather/search?query=a")
    assert response.status_code == 422


def test_compare_duplicate_locations_returns_422():
    response = client.get("/api/weather/compare?location_ids=1&location_ids=1")
    assert response.status_code == 422