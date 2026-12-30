"""Testy CRUD, filtrowania, walidacji i kaskadowego usuwania dla /api/locations."""

import pytest
from fastapi.testclient import TestClient


def test_list_locations_empty(client: TestClient) -> None:
    response = client.get("/api/locations")
    assert response.status_code == 200
    assert response.json() == []


def test_create_location_success_and_defaults(client: TestClient) -> None:
    payload = {
        "name": "Kraków",
        "country": "Polska",
        "latitude": 50.0647,
        "longitude": 19.945,
    }
    response = client.post("/api/locations", json=payload)
    assert response.status_code == 201

    data = response.json()
    assert data["id"] >= 1
    assert data["name"] == "Kraków"
    assert data["country"] == "Polska"
    assert data["admin1"] is None
    assert data["latitude"] == 50.0647
    assert data["longitude"] == 19.945
    assert data["timezone"] == "auto"
    assert data["is_favorite"] is True
    assert data["notes"] is None
    assert "created_at" in data


def test_get_location_by_id(client: TestClient, created_location: dict) -> None:
    response = client.get(f"/api/locations/{created_location['id']}")
    assert response.status_code == 200
    assert response.json()["name"] == "Warszawa"
    assert response.json()["admin1"] == "Mazowieckie"


def test_update_location_partial_patch(client: TestClient, created_location: dict) -> None:
    location_id = created_location["id"]
    response = client.patch(
        f"/api/locations/{location_id}",
        json={"is_favorite": False, "notes": "Zaktualizowana notatka"},
    )
    assert response.status_code == 200

    updated = response.json()
    assert updated["is_favorite"] is False
    assert updated["notes"] == "Zaktualizowana notatka"
    assert updated["name"] == created_location["name"]
    assert updated["latitude"] == created_location["latitude"]


def test_delete_location_success(client: TestClient, created_location: dict) -> None:
    location_id = created_location["id"]
    delete_resp = client.delete(f"/api/locations/{location_id}")
    assert delete_resp.status_code == 204
    assert delete_resp.content == b""

    get_resp = client.get(f"/api/locations/{location_id}")
    assert get_resp.status_code == 404


def test_list_locations_search_country_and_favorite_filters(client: TestClient) -> None:
    locations = [
        {
            "name": "Gdańsk",
            "country": "Polska",
            "admin1": "Pomorskie",
            "latitude": 54.352,
            "longitude": 18.6466,
            "is_favorite": True,
        },
        {
            "name": "Białystok",
            "country": "Polska",
            "admin1": "Podlaskie",
            "latitude": 53.1325,
            "longitude": 23.1688,
            "is_favorite": False,
        },
        {
            "name": "Berlin",
            "country": "Niemcy",
            "admin1": "Berlin",
            "latitude": 52.52,
            "longitude": 13.405,
            "is_favorite": True,
        },
    ]
    for loc in locations:
        assert client.post("/api/locations", json=loc).status_code == 201

    # Wyszukiwanie po nazwie (case-insensitive + spacje)
    by_name = client.get("/api/locations", params={"search": "  gdań  "})
    assert by_name.status_code == 200
    assert [item["name"] for item in by_name.json()] == ["Gdańsk"]

    # Wyszukiwanie po regionie admin1
    by_admin1 = client.get("/api/locations", params={"search": "podlask"})
    assert by_admin1.status_code == 200
    assert [item["name"] for item in by_admin1.json()] == ["Białystok"]

    # Wyszukiwanie po kraju
    by_country = client.get("/api/locations", params={"country": "polsk"})
    assert by_country.status_code == 200
    assert [item["name"] for item in by_country.json()] == ["Gdańsk", "Białystok"]

    # Filtrowanie po is_favorite
    favorites = client.get("/api/locations", params={"is_favorite": "true"})
    assert favorites.status_code == 200
    assert [item["name"] for item in favorites.json()] == ["Gdańsk", "Berlin"]

    non_favorites = client.get("/api/locations", params={"is_favorite": "false"})
    assert non_favorites.status_code == 200
    assert [item["name"] for item in non_favorites.json()] == ["Białystok"]

    # Połączenie filtrów country + is_favorite
    combined = client.get(
        "/api/locations",
        params={"country": "Polska", "is_favorite": "true"},
    )
    assert combined.status_code == 200
    assert [item["name"] for item in combined.json()] == ["Gdańsk"]


def test_create_location_duplicate_coordinates_returns_409(
    client: TestClient,
    sample_location_payload: dict,
) -> None:
    assert client.post("/api/locations", json=sample_location_payload).status_code == 201
    duplicate = client.post("/api/locations", json=sample_location_payload)
    assert duplicate.status_code == 409
    assert "współrzędnych" in duplicate.json()["detail"]


def test_update_location_duplicate_coordinates_returns_409(
    client: TestClient,
    created_location: dict,
) -> None:
    other = client.post(
        "/api/locations",
        json={
            "name": "Wrocław",
            "country": "Polska",
            "latitude": 51.1079,
            "longitude": 17.0385,
        },
    )
    assert other.status_code == 201
    other_id = other.json()["id"]

    conflict = client.patch(
        f"/api/locations/{other_id}",
        json={
            "latitude": created_location["latitude"],
            "longitude": created_location["longitude"],
        },
    )
    assert conflict.status_code == 409


def test_location_not_found_returns_404(client: TestClient) -> None:
    assert client.get("/api/locations/9999").status_code == 404
    assert client.patch("/api/locations/9999", json={"notes": "test"}).status_code == 404
    assert client.delete("/api/locations/9999").status_code == 404


@pytest.mark.parametrize(
    "bad_fields",
    [
        {"name": ""},
        {"country": ""},
        {"latitude": -90.1},
        {"latitude": 90.1},
        {"longitude": -180.1},
        {"longitude": 180.1},
        {"timezone": ""},
        {"name": "A" * 101},
    ],
)
def test_create_location_validation_errors(
    client: TestClient,
    sample_location_payload: dict,
    bad_fields: dict,
) -> None:
    payload = {**sample_location_payload, **bad_fields}
    response = client.post("/api/locations", json=payload)
    assert response.status_code == 422


def test_list_locations_invalid_query_params_returns_422(client: TestClient) -> None:
    assert client.get("/api/locations", params={"search": ""}).status_code == 422
    assert client.get("/api/locations", params={"country": ""}).status_code == 422


def test_delete_location_cascades_weather_records_and_reports(
    client: TestClient,
    created_location: dict,
) -> None:
    location_id = created_location["id"]

    record_resp = client.post(
        "/api/weather-records",
        json={
            "location_id": location_id,
            "recorded_at": "2026-12-28T12:00:00Z",
            "record_type": "current",
            "temperature_c": 4.5,
        },
    )
    assert record_resp.status_code == 201
    record_id = record_resp.json()["id"]

    report_resp = client.post(
        "/api/reports",
        json={
            "location_id": location_id,
            "title": "Raport grudniowy",
            "date_from": "2026-12-01",
            "date_to": "2026-12-28",
            "avg_temp_c": 2.0,
            "min_temp_c": -3.0,
            "max_temp_c": 7.5,
            "total_precipitation_mm": 18.2,
            "avg_wind_speed_kmh": 14.0,
            "avg_cloud_cover_pct": 65.0,
            "summary_text": "Umiarkowana zima.",
        },
    )
    assert report_resp.status_code == 201
    report_id = report_resp.json()["id"]

    assert client.delete(f"/api/locations/{location_id}").status_code == 204
    assert client.get(f"/api/weather-records/{record_id}").status_code == 404
    assert client.get(f"/api/reports/{report_id}").status_code == 404
    assert client.get("/api/weather-records").json() == []
    assert client.get("/api/reports").json() == []
