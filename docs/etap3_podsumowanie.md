# Etap 3 — Postęp prac, logika biznesowa i testy API (WeatherWise)

**Przedmiot:** Programowanie aplikacji webowych w Pythonie (*Data Science — Pracownia specjalistyczna*)  
**Temat 4:** **WeatherWise** — aplikacja do analizy pogody i planowania aktywności  
**Etap 3:** Implementacja podstawowych funkcjonalności (logika biznesowa, integracja z bazą, walidacja i testy API)  
**Repozytorium GitHub:** https://github.com/mrFelipe00/projetk_pogoda

---

## 1. Podział zadań w Etapie 3

Aby uniknąć konfliktów w repozytorium, prace w Etapie 3 podzielono między członków zespołu następująco:

- **Filip (`feat/etap3-weather-logic`)** — logika biznesowa modułu pogodowego (synchronizacja pogody z bazą SQLite, porównywanie lokalizacji) oraz testy endpointów pogodowych (`tests/test_weather.py`).
- **Paweł (`feat/etap3-crud-tests`)** — zestaw testów automatycznych CRUD, wyszukiwania/filtrowania, walidacji i integralności bazy dla zasobów `locations`, `weather-records`, `activities` i `reports` (`tests/conftest.py` + 4 moduły testowe) oraz aktualizacja dokumentacji postępu projektu.
- **Daniel i Maciek** — wsparcie testów i złożenie finalnej dokumentacji na CEZ (ich główne zadania: frontend i moduł Data Science startują w Etapach 4 i 5).

---

## 2. Moduł pogodowy — logika biznesowa (Filip)

Rozbudowano warstwę serwisową (`app/services/weather_service.py`), schematy danych (`app/schemas/weather.py`) oraz router (`app/routers/weather.py`) o dwie funkcje łączące zewnętrzne API Open-Meteo z bazą danych SQLite.

### 2.1. Synchronizacja bieżącej pogody z bazą danych

- **Endpoint:** `POST /api/weather/locations/{location_id}/sync`
- **Działanie:** wyszukuje zapisaną lokalizację w tabeli `locations` po jej identyfikatorze, pobiera aktualne warunki pogodowe z Open-Meteo na podstawie jej współrzędnych geograficznych, a następnie zapisuje nowy pomiar w tabeli `weather_records`.
- **Obsługa błędów:**
  - `404 Not Found` — gdy lokalizacja o podanym ID nie istnieje,
  - `502 Bad Gateway` / `503 Service Unavailable` — w przypadku błędu HTTP lub przekroczenia czasu odpowiedzi po stronie Open-Meteo.

**Przykładowe żądanie:**
```http
POST /api/weather/locations/1/sync
```

**Odpowiedź poprawna (`201 Created`):**
```json
{
  "id": 1,
  "location_id": 1,
  "recorded_at": "2026-12-28T20:00:00",
  "record_type": "current",
  "temperature_c": 2.5,
  "temp_min_c": null,
  "temp_max_c": null,
  "precipitation_mm": 0.05,
  "wind_speed_kmh": 15.5,
  "cloud_cover_pct": 100,
  "weather_code": 51,
  "fetched_at": "2026-12-28T19:06:06.562060"
}
```

**Odpowiedź błędna — brak lokalizacji (`404 Not Found`):**
```json
{
  "detail": "Nie znaleziono lokalizacji o id=200."
}
```

### 2.2. Porównanie aktualnej pogody między lokalizacjami

- **Endpoint:** `GET /api/weather/compare?location_ids=1&location_ids=2`
- **Działanie:** przyjmuje od 2 do 10 identyfikatorów zapisanych lokalizacji, usuwa duplikaty z zachowaniem kolejności oraz pobiera dane z bazy jednym zapytaniem `SELECT ... WHERE id IN (...)` (eliminacja problemu zapytań N+1). Następnie równolegle pobiera bieżącą pogodę dla wszystkich miast (`asyncio.gather`) i wyznacza lokalizację najcieplejszą (`warmest_location`), najchłodniejszą (`coldest_location`), najbardziej wietrzną (`windiest_location`) oraz różnicę temperatur (`temperature_diff_c`).
- **Obsługa błędów:**
  - `422 Unprocessable Entity` — przy podaniu mniej niż 2 różnych lokalizacji,
  - `404 Not Found` — z listą wszystkich brakujących identyfikatorów.

**Przykładowe żądanie:**
```http
GET /api/weather/compare?location_ids=1&location_ids=2
```

**Odpowiedź poprawna (`200 OK`):**
```json
{
  "locations": [
    {
      "location_id": 1,
      "name": "Białystok",
      "country": "Polska",
      "weather": {
        "latitude": 53.13333,
        "longitude": 23.16433,
        "recorded_at": "2026-12-28T20:15:00",
        "record_type": "current",
        "temperature_c": 2.5,
        "precipitation_mm": 0.03,
        "wind_speed_kmh": 15.5,
        "cloud_cover_pct": 100,
        "weather_code": 51
      }
    },
    {
      "location_id": 2,
      "name": "Gdańsk",
      "country": "Polska",
      "weather": {
        "latitude": 54.35205,
        "longitude": 18.64637,
        "recorded_at": "2026-12-28T20:15:00",
        "record_type": "current",
        "temperature_c": 4.8,
        "precipitation_mm": 0.0,
        "wind_speed_kmh": 21.2,
        "cloud_cover_pct": 75,
        "weather_code": 3
      }
    }
  ],
  "warmest_location": "Gdańsk",
  "coldest_location": "Białystok",
  "windiest_location": "Gdańsk",
  "temperature_diff_c": 2.3
}
```

**Odpowiedź błędna — zduplikowane ID (`422 Unprocessable Entity`):**
```json
{
  "detail": "Podaj co najmniej 2 różne lokalizacje do porównania."
}
```

**Odpowiedź błędna — nieistniejące ID (`404 Not Found`):**
```json
{
  "detail": "Nie znaleziono lokalizacji o id: 9999."
}
```

### 2.3. Weryfikacja modułu pogodowego
- Ścieżki poprawne (`201`, `200`) oraz przypadki błędne (`404`, `422`) przetestowano ręcznie w Swagger UI (`/docs`).
- Dodano testy automatyczne w `tests/test_weather.py` uruchamiane przez `pytest` (weryfikacja `/api/health` oraz walidacji parametrów `/api/weather/search` i `/api/weather/compare` — 3 testy).

---

## 3. Testy automatyczne CRUD, filtrowania i walidacji (Paweł)

Dodano infrastrukturę testową oraz komplet testów automatycznych (`pytest` + `fastapi.testclient.TestClient`) dla wszystkich zasobów bazodanowych.

### 3.1. Izolowane środowisko testowe (`tests/conftest.py`)
- Każdy test korzysta z osobnej bazy **SQLite w pamięci** (`sqlite:///:memory:` ze `StaticPool`) oraz aktywnego `PRAGMA foreign_keys=ON`.
- Zależność `get_db` jest nadpisywana w `app.dependency_overrides`, a produkcyjne `init_db` jest wyłączane na czas testu, dzięki czemu testy **nie modyfikują lokalnego pliku `weatherwise.db`**.

### 3.2. Zakres testów (`70` przypadków testowych)

| Plik testowy | Testowany zasób | Liczba testów | Zakres weryfikacji |
| --- | --- | --- | --- |
| `tests/test_locations.py` | `/api/locations` | 19 | Pełny CRUD (`POST`/`GET`/`PATCH`/`DELETE`), domyślne pola, filtry (`search` po nazwie/kraju/`admin1`, `country`, `is_favorite`), konflikty `409` dla duplikatu współrzędnych (`POST` i `PATCH`), błędy `404` i `422` (zakresy `lat`/`lon`, puste pola, parametry zapytań), kaskadowe usuwanie powiązanych `weather_records` i `weather_reports` |
| `tests/test_weather_records.py` | `/api/weather-records` | 20 | Pełny CRUD (`POST`/`GET`/`PATCH`/`DELETE`), filtry (`location_id`, `record_type`, `date_from`, `date_to`), sortowanie malejąco po `recorded_at`, `limit`, błędy `404` (nieistniejąca lokalizacja / rekord), błędy `422` (zakresy temperatur, opadów, wiatru, zachmurzenia, `weather_code`, `temp_min_c > temp_max_c` przy `POST` i częściowym `PATCH`) |
| `tests/test_activities.py` | `/api/activities` | 17 | Pełny CRUD (`POST`/`GET`/`PUT`/`PATCH`/`DELETE`), sortowanie alfabetyczne, wyszukiwanie `search` po nazwie i opisie, konflikty `409` dla duplikatu nazwy (`POST`, `PUT`, `PATCH`), błędy `404` i `422` (krótka nazwa, zakresy progów pogodowych, `min_temp_c > max_temp_c` przy `POST` i częściowym `PATCH`) |
| `tests/test_reports.py` | `/api/reports` | 14 | Pełny CRUD (`POST`/`GET`/`DELETE`), filtrowanie po `location_id`, błędy `404` (nieistniejąca lokalizacja / raport), błędy `422` (`date_from > date_to`, `min_temp_c > max_temp_c`, ujemne opady/wiatr, zachmurzenie spoza `0–100`, pusty opis) |

### 3.3. Uruchomienie testów

```powershell
.\.venv\Scripts\Activate.ps1
pytest -v
```

---

## 4. Kolejne kroki do domknięcia Etapu 3

1. Zmergowanie branchy `feat/etap3-weather-logic` (Filip) oraz `feat/etap3-crud-tests` (Paweł) do `main` przez Pull Requesty.
2. Uruchomienie pełnego pakietu `pytest -v` na zmergowanym `main` (łącznie testy pogodowe + testy CRUD).
3. Ewentualne dopisanie dodatkowych testów mockujących Open-Meteo dla `sync`/`compare` oraz przygotowanie końcowej paczki / dokumentacji Etapu 3 na CEZ.
