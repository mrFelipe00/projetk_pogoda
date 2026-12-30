"""Testy CRUD, filtrowania i błędów walidacji dla /api/weather-records."""

import pytest
from fastapi.testclient import TestClient


def _record_payload(location_id: int, **overrides) -> dict:
    base = {
        "location_id": location_id,
        "recorded_at": "2026-12-28T10:00:00Z",
        "record_type": "current",
        "temperature_c": 5.5,
        "temp_min_c": 2.0,
        "temp_max_c": 8.0,
        "precipitation_mm": 1.2,
        "wind_speed_kmh": 14.5,
        "cloud_cover_pct": 60,
        "weather_code": 3,
    }
    return {**base, **overrides}


def test_create_and_get_weather_record(
    client: TestClient,
    created_location: dict,
) -> None:
    payload = {
        "location_id": created_location["id"],
        "recorded_at": "2026-12-28T12:00:00Z",
        "temperature_c": 3.2,
    }
    create_resp = client.post("/api/weather-records", json=payload)
    assert create_resp.status_code == 201

    created = create_resp.json()
    assert created["id"] >= 1
    assert created["location_id"] == created_location["id"]
    assert created["record_type"] == "current"
    assert created["temperature_c"] == 3.2
    assert created["precipitation_mm"] == 0.0
    assert created["wind_speed_kmh"] == 0.0
    assert created["cloud_cover_pct"] == 0
    assert created["weather_code"] is None
    assert "fetched_at" in created

    get_resp = client.get(f"/api/weather-records/{created['id']}")
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == created["id"]


def test_update_weather_record_partial_patch(
    client: TestClient,
    created_location: dict,
) -> None:
    create_resp = client.post(
        "/api/weather-records",
        json=_record_payload(created_location["id"]),
    )
    assert create_resp.status_code == 201
    record_id = create_resp.json()["id"]

    patch_resp = client.patch(
        f"/api/weather-records/{record_id}",
        json={"temperature_c": 6.8, "cloud_cover_pct": 40, "temp_max_c": 9.5},
    )
    assert patch_resp.status_code == 200

    updated = patch_resp.json()
    assert updated["temperature_c"] == 6.8
    assert updated["cloud_cover_pct"] == 40
    assert updated["temp_min_c"] == 2.0
    assert updated["temp_max_c"] == 9.5


def test_delete_weather_record(
    client: TestClient,
    created_location: dict,
) -> None:
    create_resp = client.post(
        "/api/weather-records",
        json=_record_payload(created_location["id"]),
    )
    record_id = create_resp.json()["id"]

    delete_resp = client.delete(f"/api/weather-records/{record_id}")
    assert delete_resp.status_code == 204
    assert client.get(f"/api/weather-records/{record_id}").status_code == 404


def test_list_weather_records_filters_ordering_and_limit(
    client: TestClient,
    created_location: dict,
) -> None:
    second_loc = client.post(
        "/api/locations",
        json={
            "name": "Gdańsk",
            "country": "Polska",
            "latitude": 54.352,
            "longitude": 18.6466,
        },
    ).json()

    r1 = client.post(
        "/api/weather-records",
        json=_record_payload(
            created_location["id"],
            recorded_at="2026-12-20T08:00:00Z",
            record_type="historical",
            temperature_c=1.0,
        ),
    ).json()
    r2 = client.post(
        "/api/weather-records",
        json=_record_payload(
            created_location["id"],
            recorded_at="2026-12-25T12:00:00Z",
            record_type="current",
            temperature_c=4.0,
        ),
    ).json()
    r3 = client.post(
        "/api/weather-records",
        json=_record_payload(
            second_loc["id"],
            recorded_at="2026-12-29T18:00:00Z",
            record_type="forecast",
            temperature_c=7.0,
        ),
    ).json()

    # Domyślna kolejność malejąco po recorded_at
    all_records = client.get("/api/weather-records")
    assert all_records.status_code == 200
    assert [r["id"] for r in all_records.json()] == [r3["id"], r2["id"], r1["id"]]

    # Filtr po location_id
    loc1_records = client.get(
        "/api/weather-records",
        params={"location_id": created_location["id"]},
    )
    assert [r["id"] for r in loc1_records.json()] == [r2["id"], r1["id"]]

    # Filtr po record_type
    forecast_only = client.get(
        "/api/weather-records",
        params={"record_type": "forecast"},
    )
    assert [r["id"] for r in forecast_only.json()] == [r3["id"]]

    # Filtr po zakresie dat (date_from, date_to)
    date_range = client.get(
        "/api/weather-records",
        params={
            "date_from": "2026-12-21T00:00:00Z",
            "date_to": "2026-12-28T23:59:59Z",
        },
    )
    assert [r["id"] for r in date_range.json()] == [r2["id"]]

    # Parametr limit
    limited = client.get("/api/weather-records", params={"limit": 2})
    assert len(limited.json()) == 2
    assert [r["id"] for r in limited.json()] == [r3["id"], r2["id"]]


def test_create_weather_record_nonexistent_location_returns_404(client: TestClient) -> None:
    response = client.post("/api/weather-records", json=_record_payload(9999))
    assert response.status_code == 404


def test_weather_record_not_found_returns_404(client: TestClient) -> None:
    assert client.get("/api/weather-records/9999").status_code == 404
    assert (
        client.patch("/api/weather-records/9999", json={"temperature_c": 10.0}).status_code
        == 404
    )
    assert client.delete("/api/weather-records/9999").status_code == 404


@pytest.mark.parametrize(
    "bad_fields",
    [
        {"location_id": 0},
        {"record_type": "invalid_type"},
        {"temperature_c": -100.1},
        {"temperature_c": 70.1},
        {"temp_min_c": 15.0, "temp_max_c": 10.0},
        {"precipitation_mm": -0.5},
        {"wind_speed_kmh": -1.0},
        {"cloud_cover_pct": -1},
        {"cloud_cover_pct": 101},
        {"weather_code": 100},
        {"weather_code": -1},
    ],
)
def test_create_weather_record_validation_errors(
    client: TestClient,
    created_location: dict,
    bad_fields: dict,
) -> None:
    payload = {**_record_payload(created_location["id"]), **bad_fields}
    response = client.post("/api/weather-records", json=payload)
    assert response.status_code == 422


def test_update_weather_record_invalid_temp_range_returns_422(
    client: TestClient,
    created_location: dict,
) -> None:
    record_id = client.post(
        "/api/weather-records",
        json=_record_payload(created_location["id"], temp_min_c=2.0, temp_max_c=8.0),
    ).json()["id"]

    # Oba pola naraz w PATCH
    both_invalid = client.patch(
        f"/api/weather-records/{record_id}",
        json={"temp_min_c": 12.0, "temp_max_c": 6.0},
    )
    assert both_invalid.status_code == 422

    # Tylko temp_min_c > istniejące temp_max_c (8.0)
    min_above_existing_max = client.patch(
        f"/api/weather-records/{record_id}",
        json={"temp_min_c": 10.0},
    )
    assert min_above_existing_max.status_code == 422

    # Tylko temp_max_c < istniejące temp_min_c (2.0)
    max_below_existing_min = client.patch(
        f"/api/weather-records/{record_id}",
        json={"temp_max_c": 0.5},
    )
    assert max_below_existing_min.status_code == 422


def test_list_weather_records_invalid_query_params_returns_422(client: TestClient) -> None:
    assert client.get("/api/weather-records", params={"location_id": 0}).status_code == 422
    assert (
        client.get("/api/weather-records", params={"record_type": "hourly"}).status_code
        == 422
    )
    assert client.get("/api/weather-records", params={"limit": 0}).status_code == 422
    assert client.get("/api/weather-records", params={"limit": 501}).status_code == 422
