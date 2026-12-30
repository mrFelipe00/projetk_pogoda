"""Testy CRUD, filtrowania i błędów walidacji dla /api/reports."""

import pytest
from fastapi.testclient import TestClient


def _report_payload(location_id: int, **overrides) -> dict:
    base = {
        "location_id": location_id,
        "title": "Podsumowanie tygodnia",
        "date_from": "2026-12-20",
        "date_to": "2026-12-27",
        "avg_temp_c": 3.5,
        "min_temp_c": -1.0,
        "max_temp_c": 8.0,
        "total_precipitation_mm": 12.4,
        "avg_wind_speed_kmh": 16.0,
        "avg_cloud_cover_pct": 70.0,
        "summary_text": "Chłodny, umiarkowanie wietrzny tydzień.",
    }
    return {**base, **overrides}


def test_create_and_get_report(client: TestClient, created_location: dict) -> None:
    create_resp = client.post(
        "/api/reports",
        json=_report_payload(created_location["id"]),
    )
    assert create_resp.status_code == 201

    created = create_resp.json()
    assert created["id"] >= 1
    assert created["location_id"] == created_location["id"]
    assert created["title"] == "Podsumowanie tygodnia"
    assert created["date_from"] == "2026-12-20"
    assert created["date_to"] == "2026-12-27"
    assert "created_at" in created

    get_resp = client.get(f"/api/reports/{created['id']}")
    assert get_resp.status_code == 200
    assert get_resp.json()["summary_text"] == created["summary_text"]


def test_delete_report(client: TestClient, created_location: dict) -> None:
    created = client.post(
        "/api/reports",
        json=_report_payload(created_location["id"]),
    ).json()

    delete_resp = client.delete(f"/api/reports/{created['id']}")
    assert delete_resp.status_code == 204
    assert client.get(f"/api/reports/{created['id']}").status_code == 404


def test_list_reports_filter_by_location(
    client: TestClient,
    created_location: dict,
) -> None:
    second_loc = client.post(
        "/api/locations",
        json={
            "name": "Kraków",
            "country": "Polska",
            "latitude": 50.0647,
            "longitude": 19.945,
        },
    ).json()

    rep1 = client.post(
        "/api/reports",
        json=_report_payload(created_location["id"], title="Raport Warszawa #1"),
    ).json()
    rep2 = client.post(
        "/api/reports",
        json=_report_payload(second_loc["id"], title="Raport Kraków #1"),
    ).json()
    rep3 = client.post(
        "/api/reports",
        json=_report_payload(created_location["id"], title="Raport Warszawa #2"),
    ).json()

    all_reports = client.get("/api/reports")
    assert all_reports.status_code == 200
    assert {r["id"] for r in all_reports.json()} == {rep1["id"], rep2["id"], rep3["id"]}

    loc1_reports = client.get(
        "/api/reports",
        params={"location_id": created_location["id"]},
    )
    assert loc1_reports.status_code == 200
    assert {r["id"] for r in loc1_reports.json()} == {rep1["id"], rep3["id"]}

    loc2_reports = client.get(
        "/api/reports",
        params={"location_id": second_loc["id"]},
    )
    assert [r["id"] for r in loc2_reports.json()] == [rep2["id"]]


def test_create_report_nonexistent_location_returns_404(client: TestClient) -> None:
    response = client.post("/api/reports", json=_report_payload(9999))
    assert response.status_code == 404


def test_report_not_found_returns_404(client: TestClient) -> None:
    assert client.get("/api/reports/9999").status_code == 404
    assert client.delete("/api/reports/9999").status_code == 404


@pytest.mark.parametrize(
    "bad_fields",
    [
        {"location_id": 0},
        {"title": "A"},
        {"date_from": "2026-12-28", "date_to": "2026-12-20"},
        {"min_temp_c": 12.0, "max_temp_c": 5.0},
        {"total_precipitation_mm": -0.1},
        {"avg_wind_speed_kmh": -2.0},
        {"avg_cloud_cover_pct": -1.0},
        {"avg_cloud_cover_pct": 100.1},
        {"summary_text": ""},
    ],
)
def test_create_report_validation_errors(
    client: TestClient,
    created_location: dict,
    bad_fields: dict,
) -> None:
    payload = {**_report_payload(created_location["id"]), **bad_fields}
    response = client.post("/api/reports", json=payload)
    assert response.status_code == 422


def test_list_reports_invalid_location_id_returns_422(client: TestClient) -> None:
    assert client.get("/api/reports", params={"location_id": 0}).status_code == 422
