"""Testy CRUD, filtrowania i błędów walidacji dla /api/activities."""

import pytest
from fastapi.testclient import TestClient


def _activity_payload(**overrides) -> dict:
    base = {
        "name": "Bieganie",
        "description": "Trening biegowy na świeżym powietrzu",
        "min_temp_c": 5.0,
        "max_temp_c": 22.0,
        "max_precipitation_mm": 0.5,
        "max_wind_speed_kmh": 25.0,
        "max_cloud_cover_pct": 80,
    }
    return {**base, **overrides}


def test_create_and_get_activity_with_defaults(client: TestClient) -> None:
    payload = {
        "name": "Spacer",
        "min_temp_c": 0.0,
        "max_temp_c": 28.0,
    }
    create_resp = client.post("/api/activities", json=payload)
    assert create_resp.status_code == 201

    created = create_resp.json()
    assert created["id"] >= 1
    assert created["name"] == "Spacer"
    assert created["description"] is None
    assert created["max_precipitation_mm"] == 0.0
    assert created["max_wind_speed_kmh"] == 30.0
    assert created["max_cloud_cover_pct"] == 100
    assert "created_at" in created

    get_resp = client.get(f"/api/activities/{created['id']}")
    assert get_resp.status_code == 200
    assert get_resp.json()["name"] == "Spacer"


def test_replace_activity_put(client: TestClient) -> None:
    created = client.post("/api/activities", json=_activity_payload()).json()

    put_payload = {
        "name": "Jazda na rowerze",
        "description": "Wycieczka szosowa",
        "min_temp_c": 10.0,
        "max_temp_c": 26.0,
        "max_precipitation_mm": 0.0,
        "max_wind_speed_kmh": 20.0,
        "max_cloud_cover_pct": 70,
    }
    put_resp = client.put(f"/api/activities/{created['id']}", json=put_payload)
    assert put_resp.status_code == 200

    replaced = put_resp.json()
    assert replaced["name"] == "Jazda na rowerze"
    assert replaced["min_temp_c"] == 10.0
    assert replaced["max_wind_speed_kmh"] == 20.0


def test_update_activity_partial_patch(client: TestClient) -> None:
    created = client.post("/api/activities", json=_activity_payload()).json()

    patch_resp = client.patch(
        f"/api/activities/{created['id']}",
        json={"max_wind_speed_kmh": 18.0, "description": "Krótki bieg poranny"},
    )
    assert patch_resp.status_code == 200

    updated = patch_resp.json()
    assert updated["max_wind_speed_kmh"] == 18.0
    assert updated["description"] == "Krótki bieg poranny"
    assert updated["name"] == "Bieganie"
    assert updated["min_temp_c"] == 5.0


def test_delete_activity(client: TestClient) -> None:
    created = client.post("/api/activities", json=_activity_payload()).json()

    delete_resp = client.delete(f"/api/activities/{created['id']}")
    assert delete_resp.status_code == 204
    assert client.get(f"/api/activities/{created['id']}").status_code == 404


def test_list_activities_search_and_ordering(client: TestClient) -> None:
    activities = [
        _activity_payload(name="Trekking", description="Wędrówki górskie"),
        _activity_payload(name="Bieganie", description="Trening w parku"),
        _activity_payload(name="Rower", description="Jazda po ścieżkach górskich"),
    ]
    for activity in activities:
        assert client.post("/api/activities", json=activity).status_code == 201

    # Domyślne sortowanie alfabetyczne po nazwie
    all_resp = client.get("/api/activities")
    assert all_resp.status_code == 200
    assert [a["name"] for a in all_resp.json()] == ["Bieganie", "Rower", "Trekking"]

    # Wyszukiwanie po nazwie
    by_name = client.get("/api/activities", params={"search": "row"})
    assert [a["name"] for a in by_name.json()] == ["Rower"]

    # Wyszukiwanie po opisie
    by_desc = client.get("/api/activities", params={"search": "górsk"})
    assert [a["name"] for a in by_desc.json()] == ["Rower", "Trekking"]


def test_duplicate_activity_name_returns_409_on_post_put_and_patch(
    client: TestClient,
) -> None:
    a1 = client.post("/api/activities", json=_activity_payload(name="Bieganie")).json()
    a2 = client.post("/api/activities", json=_activity_payload(name="Rower")).json()

    # Duplikat przy POST
    assert (
        client.post("/api/activities", json=_activity_payload(name="Bieganie")).status_code
        == 409
    )

    # Duplikat przy PUT
    assert (
        client.put(
            f"/api/activities/{a2['id']}",
            json=_activity_payload(name=a1["name"]),
        ).status_code
        == 409
    )

    # Duplikat przy PATCH
    assert (
        client.patch(
            f"/api/activities/{a2['id']}",
            json={"name": a1["name"]},
        ).status_code
        == 409
    )


def test_activity_not_found_returns_404(client: TestClient) -> None:
    assert client.get("/api/activities/9999").status_code == 404
    assert client.put("/api/activities/9999", json=_activity_payload()).status_code == 404
    assert (
        client.patch("/api/activities/9999", json={"max_wind_speed_kmh": 15.0}).status_code
        == 404
    )
    assert client.delete("/api/activities/9999").status_code == 404


@pytest.mark.parametrize(
    "bad_fields",
    [
        {"name": "A"},
        {"min_temp_c": 25.0, "max_temp_c": 10.0},
        {"min_temp_c": -61.0},
        {"max_temp_c": 61.0},
        {"max_precipitation_mm": -1.0},
        {"max_wind_speed_kmh": -5.0},
        {"max_cloud_cover_pct": -1},
        {"max_cloud_cover_pct": 101},
    ],
)
def test_create_activity_validation_errors(client: TestClient, bad_fields: dict) -> None:
    payload = _activity_payload(**bad_fields)
    response = client.post("/api/activities", json=payload)
    assert response.status_code == 422


def test_update_activity_patch_invalid_temp_range_returns_422(client: TestClient) -> None:
    activity_id = client.post(
        "/api/activities",
        json=_activity_payload(min_temp_c=5.0, max_temp_c=20.0),
    ).json()["id"]

    # Oba pola naraz w PATCH
    assert (
        client.patch(
            f"/api/activities/{activity_id}",
            json={"min_temp_c": 25.0, "max_temp_c": 15.0},
        ).status_code
        == 422
    )

    # Tylko min_temp_c > istniejące max_temp_c (20.0)
    assert (
        client.patch(
            f"/api/activities/{activity_id}",
            json={"min_temp_c": 22.0},
        ).status_code
        == 422
    )

    # Tylko max_temp_c < istniejące min_temp_c (5.0)
    assert (
        client.patch(
            f"/api/activities/{activity_id}",
            json={"max_temp_c": 2.0},
        ).status_code
        == 422
    )


def test_list_activities_invalid_search_returns_422(client: TestClient) -> None:
    assert client.get("/api/activities", params={"search": ""}).status_code == 422
