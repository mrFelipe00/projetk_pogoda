# Etap 3 — Implementacja podstawowych funkcjonalności, logiki biznesowej i testów API (WeatherWise)

**Przedmiot:** Programowanie aplikacji webowych w Pythonie (*Data Science — Pracownia specjalistyczna*)  
**Temat 4:** **WeatherWise** — aplikacja do analizy pogody i planowania aktywności  
**Etap 3:** Implementacja podstawowych funkcjonalności (CRUD, wyszukiwanie i filtrowanie, logika biznesowa, walidacja, obsługa błędów HTTP i testy API)  
**Status:** ✅ Zrealizowany  
**Repozytorium GitHub:** https://github.com/mrFelipe00/projetk_pogoda  
**Dokumentacja interaktywna (lokalnie):** Swagger UI `http://127.0.0.1:8000/docs` | ReDoc `http://127.0.0.1:8000/redoc`

---

## 1. Zakres i podział prac w Etapie 3

Prace w Etapie 3 zrealizowano zgodnie z harmonogramem i połączono na gałęzi `main` przez Pull Requesty:

- **Filip (PR #5 — `feat/etap3-weather-logic`):** logika biznesowa modułu pogodowego (synchronizacja bieżącej pogody z bazą SQLite, równoległe porównywanie lokalizacji) oraz testy endpointów pogodowych (`tests/test_weather.py`).
- **Paweł (PR #6 — `feat/etap3-crud-tests`):** izolowane środowisko testowe (`tests/conftest.py`), 70 testów automatycznych CRUD, wyszukiwania/filtrowania, walidacji i kaskadowego usuwania dla zasobów `locations`, `weather-records`, `activities` i `reports` oraz dokumentacja Etapu 3.
- **Daniel i Maciek:** przygotowanie do Etapu 4 (frontend HTML/Bootstrap 5 + `fetch()`) i Etapu 5 (moduł Data Science).

---

## 2. Zbiorcze zestawienie endpointów API (stan po Etapie 3)

Po zakończeniu Etapu 3 backend udostępnia **15 ścieżek / 27 operacji HTTP** realizujących wszystkie podstawowe funkcjonalności projektu:

| Grupa | Metoda | Ścieżka | Opis | Kody statusu |
| --- | --- | --- | --- | --- |
| **System** | `GET` | `/` | Informacje o aplikacji, etapie i linki do `/docs` oraz `/api/health` | `200` |
| **System** | `GET` | `/api/health` | Status działania API | `200` |
| **Weather** | `GET` | `/api/weather/search` | Wyszukiwanie miejscowości (Open-Meteo Geocoding) | `200`, `422`, `502`, `503` |
| **Weather** | `GET` | `/api/weather/current` | Aktualna pogoda dla współrzędnych `(lat, lon)` | `200`, `422`, `502`, `503` |
| **Weather** | `GET` | `/api/weather/forecast` | Prognoza wielodniowa (`1–16` dni) dla `(lat, lon)` | `200`, `422`, `502`, `503` |
| **Weather (Etap 3)** | `POST` | `/api/weather/locations/{location_id}/sync` | Pobranie bieżącej pogody z Open-Meteo dla zapisanej lokalizacji i zapis w `weather_records` | `201`, `404`, `422`, `502`, `503` |
| **Weather (Etap 3)** | `GET` | `/api/weather/compare` | Równoległe porównanie aktualnej pogody dla `2–10` lokalizacji | `200`, `404`, `422`, `502`, `503` |
| **Locations** | `GET` / `POST` / `GET /{id}` / `PATCH /{id}` / `DELETE /{id}` | `/api/locations` | Pełny CRUD, wyszukiwanie (`search`, `country`, `is_favorite`), `UNIQUE(lat, lon)` i kaskadowe usuwanie | `200`, `201`, `204`, `404`, `409`, `422` |
| **Weather Records** | `GET` / `POST` / `GET /{id}` / `PATCH /{id}` / `DELETE /{id}` | `/api/weather-records` | Pełny CRUD, filtry (`location_id`, `record_type`, `date_from`, `date_to`, `limit`), walidacja zakresów | `200`, `201`, `204`, `404`, `422` |
| **Activities** | `GET` / `POST` / `GET /{id}` / `PUT /{id}` / `PATCH /{id}` / `DELETE /{id}` | `/api/activities` | Pełny CRUD, wyszukiwanie `search`, unikalność nazw i walidacja progów pogodowych | `200`, `201`, `204`, `404`, `409`, `422` |
| **Weather Reports** | `GET` / `POST` / `GET /{id}` / `DELETE /{id}` | `/api/reports` | CRUD raportów pogodowych, filtrowanie po `location_id`, walidacja zakresów dat i statystyk | `200`, `201`, `204`, `404`, `422` |

---

## 3. Nowa logika biznesowa w Etapie 3 — moduł pogodowy

Rozbudowano warstwę serwisową (`app/services/weather_service.py`), schematy danych (`app/schemas/weather.py`) oraz router (`app/routers/weather.py`) o dwie funkcje łączące zewnętrzne API Open-Meteo z bazą danych SQLite.

### 3.1. Synchronizacja bieżącej pogody z bazą danych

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

### 3.2. Porównanie aktualnej pogody między lokalizacjami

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

---

## 4. Testy automatyczne API (`pytest`) — wynik: 73 passed

### 4.1. Izolowane środowisko testowe (`tests/conftest.py`)
- Każdy test CRUD korzysta z osobnej bazy **SQLite w pamięci** (`sqlite:///:memory:` ze `StaticPool`) oraz aktywnego `PRAGMA foreign_keys=ON`.
- Zależność `get_db` jest nadpisywana w `app.dependency_overrides`, a produkcyjne `init_db` jest wyłączane na czas testu, dzięki czemu testy **nie tworzą ani nie modyfikują lokalnego pliku `weatherwise.db`**.

### 4.2. Zakres testów (`73` przypadki testowe)

| Plik testowy | Testowany zasób | Liczba testów | Zakres weryfikacji |
| --- | --- | --- | --- |
| `tests/test_locations.py` | `/api/locations` | 19 | Pełny CRUD (`POST`/`GET`/`PATCH`/`DELETE`), domyślne pola, filtry (`search` po nazwie/kraju/`admin1`, `country`, `is_favorite`), konflikty `409` (`POST` i `PATCH`), błędy `404` i `422`, kaskadowe usuwanie `weather_records` i `weather_reports` |
| `tests/test_weather_records.py` | `/api/weather-records` | 20 | Pełny CRUD (`POST`/`GET`/`PATCH`/`DELETE`), filtry (`location_id`, `record_type`, `date_from`, `date_to`), sortowanie malejąco po `recorded_at`, `limit`, błędy `404` i `422` (w tym `temp_min_c > temp_max_c` przy `POST` i częściowym `PATCH`) |
| `tests/test_activities.py` | `/api/activities` | 17 | Pełny CRUD (`POST`/`GET`/`PUT`/`PATCH`/`DELETE`), sortowanie alfabetyczne, wyszukiwanie `search` po nazwie i opisie, konflikty `409` (`POST`, `PUT`, `PATCH`), błędy `404` i `422` (w tym `min_temp_c > max_temp_c` przy częściowym `PATCH`) |
| `tests/test_reports.py` | `/api/reports` | 14 | Pełny CRUD (`POST`/`GET`/`DELETE`), filtrowanie po `location_id`, błędy `404` i `422` (`date_from > date_to`, `min_temp_c > max_temp_c`, ujemne opady/wiatr, zachmurzenie spoza `0–100`, pusty opis) |
| `tests/test_weather.py` | `/api/health`, `/api/weather/*` | 3 | Weryfikacja `/api/health`, walidacja parametrów `/api/weather/search` oraz odrzucanie zduplikowanych lokalizacji (`422`) w `/api/weather/compare` |

### 4.3. Uruchomienie i weryfikacja

```powershell
.\.venv\Scripts\Activate.ps1
pytest -v
```

Wynik weryfikacji na gałęzi `main`: **`73 passed`**, brak modyfikacji lokalnej bazy danych, wszystkie ścieżki sprawdzone również w Swagger UI (`/docs`).

---

## 5. Gotowość do Etapu 4

Backend realizuje pełen zakres podstawowych funkcjonalności wymaganych w Etapie 3. W kolejnym kroku (Etap 4) Daniel rozpoczyna implementację frontendu (HTML5, CSS, Bootstrap 5, Vanilla JS `fetch()`) podpinanego bezpośrednio pod udokumentowane endpointy REST API.
