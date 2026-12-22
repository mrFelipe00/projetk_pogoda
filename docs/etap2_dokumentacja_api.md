# Etap 2 — Dokumentacja REST API i backendu (CEZ)

**Przedmiot:** Programowanie aplikacji webowych w Pythonie (*Data Science — Pracownia specjalistyczna*)  
**Temat 4:** **WeatherWise** — aplikacja do analizy pogody i planowania aktywności  
**Etap 2:** Implementacja backendu i bazy danych  
**Repozytorium GitHub:** https://github.com/mrFelipe00/projetk_pogoda  
**Dokumentacja interaktywna (lokalnie):** Swagger UI `http://127.0.0.1:8000/docs` | ReDoc `http://127.0.0.1:8000/redoc` | OpenAPI JSON `http://127.0.0.1:8000/openapi.json`

## Zespół i podział obowiązków

- **Paweł** — Backend, konfiguracja bazy danych SQLite/SQLAlchemy, modele ORM, schematy Pydantic i endpointy CRUD
- **Filip** — Integracja z zewnętrznym API pogodowym (Open-Meteo) i endpointy pogodowe
- **Daniel** — Frontend (widoki HTML/Bootstrap, komunikacja `fetch()`, wykresy Chart.js)
- **Maciek** — Moduł Data Science (analiza trendów, prognozowanie, klasyfikacja aktywności)
- **Wspólnie** — Testy API, dokumentacja projektu i prezentacja końcowa

---

## 1. Architektura backendu i bazy danych

### 1.1. Konfiguracja połączenia (`app/database.py`)
- **Silnik bazy danych:** relacyjna baza **SQLite** (`sqlite:///./weatherwise.db`) z wykorzystaniem **SQLAlchemy 2.x** ORM.
- **Integralność referencyjna:** przy każdym połączeniu z SQLite wykonywane jest polecenie `PRAGMA foreign_keys=ON`, dzięki czemu działają relacje `ON DELETE CASCADE`.
- **Zarządzanie sesją:** `SessionLocal` udostępniana przez zależność FastAPI `get_db()` (sesja zamykana automatycznie po zakończeniu obsługi żądania).
- **Inicjalizacja schematu:** funkcja `init_db()` rejestruje modele ORM i tworzy brakujące tabele przy starcie aplikacji w zdarzeniu `lifespan` (`app/main.py`).

### 1.2. Zaimplementowane tabele ORM (`app/models/`)

| Tabela | Model ORM | Klucz główny / obce | Kluczowe ograniczenia i indeksy |
| --- | --- | --- | --- |
| `locations` | `Location` | PK: `id` | `UNIQUE(latitude, longitude)`, indeks na `name`, relacje `1:N` z kaskadowym usuwaniem |
| `weather_records` | `WeatherRecord` | PK: `id`, FK: `location_id -> locations.id` (`ON DELETE CASCADE`) | Indeksy na `location_id`, `recorded_at`, `record_type` oraz złożony `(location_id, recorded_at, record_type)` |
| `activities` | `Activity` | PK: `id` | `UNIQUE(name)`, indeks na `name` |
| `weather_reports` | `WeatherReport` | PK: `id`, FK: `location_id -> locations.id` (`ON DELETE CASCADE`) | Indeks na `location_id` |

### 1.3. Integracja z zewnętrznym API pogodowym (`app/services/weather_service.py`)
- Zewnętrzny dostawca: **Open-Meteo** (nie wymaga klucza API).
- Wykorzystywane usługi:
  - Geocoding API (`https://geocoding-api.open-meteo.com/v1/search`) — wyszukiwanie miejscowości w języku polskim.
  - Forecast API (`https://api.open-meteo.com/v1/forecast`) — pobieranie aktualnej pogody i wielodniowej prognozy.
- Obsługa błędów komunikacji z zewnętrznym API (timeout `10s`):
  - `503 Service Unavailable` przy przekroczeniu czasu oczekiwania,
  - `502 Bad Gateway` przy błędzie HTTP lub braku wymaganych danych w odpowiedzi Open-Meteo.

---

## 2. Zbiorcze zestawienie endpointów API

Aktualnie aplikacja udostępnia **13 ścieżek / 25 operacji HTTP** (wszystkie dane wymieniane są w formacie `application/json`).

| Grupa | Metoda | Ścieżka | Opis | Kody statusu |
| --- | --- | --- | --- | --- |
| **System** | `GET` | `/` | Podstawowe informacje o aplikacji i linki do `/docs` oraz `/api/health` | `200` |
| **System** | `GET` | `/api/health` | Sprawdzenie statusu działania API | `200` |
| **Weather** | `GET` | `/api/weather/search` | Wyszukiwanie miejscowości (Open-Meteo Geocoding) | `200`, `422`, `502`, `503` |
| **Weather** | `GET` | `/api/weather/current` | Aktualna pogoda dla współrzędnych `(lat, lon)` | `200`, `422`, `502`, `503` |
| **Weather** | `GET` | `/api/weather/forecast` | Prognoza wielodniowa (`1–16` dni) dla `(lat, lon)` | `200`, `422`, `502`, `503` |
| **Locations** | `GET` | `/api/locations` | Lista zapisanych lokalizacji (filtry: `search`, `country`, `is_favorite`) | `200`, `422` |
| **Locations** | `POST` | `/api/locations` | Dodanie nowej lokalizacji | `201`, `409`, `422` |
| **Locations** | `GET` | `/api/locations/{location_id}` | Szczegóły lokalizacji | `200`, `404`, `422` |
| **Locations** | `PATCH` | `/api/locations/{location_id}` | Częściowa aktualizacja lokalizacji | `200`, `404`, `409`, `422` |
| **Locations** | `DELETE` | `/api/locations/{location_id}` | Usunięcie lokalizacji (kaskadowo usuwa powiązane rekordy i raporty) | `204`, `404`, `422` |
| **Weather Records** | `GET` | `/api/weather-records` | Lista rekordów pogodowych (filtry: `location_id`, `record_type`, `date_from`, `date_to`, `limit`) | `200`, `422` |
| **Weather Records** | `POST` | `/api/weather-records` | Zapisanie rekordu pogodowego dla istniejącej lokalizacji | `201`, `404`, `422` |
| **Weather Records** | `GET` | `/api/weather-records/{record_id}` | Szczegóły rekordu pogodowego | `200`, `404`, `422` |
| **Weather Records** | `PATCH` | `/api/weather-records/{record_id}` | Częściowa aktualizacja rekordu pogodowego | `200`, `404`, `422` |
| **Weather Records** | `DELETE` | `/api/weather-records/{record_id}` | Usunięcie rekordu pogodowego | `204`, `404`, `422` |
| **Activities** | `GET` | `/api/activities` | Lista aktywności (filtr: `search`) | `200`, `422` |
| **Activities** | `POST` | `/api/activities` | Dodanie nowej aktywności z progami pogodowymi | `201`, `409`, `422` |
| **Activities** | `GET` | `/api/activities/{activity_id}` | Szczegóły aktywności | `200`, `404`, `422` |
| **Activities** | `PUT` | `/api/activities/{activity_id}` | Pełna aktualizacja aktywności | `200`, `404`, `409`, `422` |
| **Activities** | `PATCH` | `/api/activities/{activity_id}` | Częściowa aktualizacja aktywności | `200`, `404`, `409`, `422` |
| **Activities** | `DELETE` | `/api/activities/{activity_id}` | Usunięcie aktywności | `204`, `404`, `422` |
| **Weather Reports** | `GET` | `/api/reports` | Lista raportów pogodowych (filtr: `location_id`) | `200`, `422` |
| **Weather Reports** | `POST` | `/api/reports` | Zapisanie raportu pogodowego dla istniejącej lokalizacji | `201`, `404`, `422` |
| **Weather Reports** | `GET` | `/api/reports/{report_id}` | Szczegóły raportu pogodowego | `200`, `404`, `422` |
| **Weather Reports** | `DELETE` | `/api/reports/{report_id}` | Usunięcie raportu pogodowego | `204`, `404`, `422` |

---

## 3. Szczegółowa specyfikacja i przykłady zapytań / odpowiedzi JSON

### 3.1. System (`/` oraz `/api/health`)

**Zapytanie:**
```http
GET / HTTP/1.1
```

**Odpowiedź `200 OK`:**
```json
{
  "app": "WeatherWise",
  "version": "0.1.0",
  "stage": "Etap 2 - backend i baza danych",
  "docs": "/docs",
  "health": "/api/health"
}
```

**Zapytanie:**
```http
GET /api/health HTTP/1.1
```

**Odpowiedź `200 OK`:**
```json
{
  "status": "ok",
  "app": "WeatherWise",
  "version": "0.1.0",
  "stage": "Etap 2 - backend i baza danych"
}
```

---

### 3.2. Pogoda — integracja z Open-Meteo (`/api/weather/*`)

#### `GET /api/weather/search`
Parametry query:
- `query` (wymagany, `2–100` znaków) — nazwa wyszukiwanej miejscowości,
- `count` (opcjonalny, domyślnie `5`, zakres `1–20`) — maksymalna liczba wyników.

**Zapytanie:**
```http
GET /api/weather/search?query=Warszawa&count=2 HTTP/1.1
```

**Odpowiedź `200 OK`:**
```json
[
  {
    "name": "Warszawa",
    "country": "Polska",
    "admin1": "Województwo mazowieckie",
    "latitude": 52.22977,
    "longitude": 21.01178,
    "timezone": "Europe/Warsaw"
  },
  {
    "name": "Warszawa",
    "country": "Polska",
    "admin1": "Województwo wielkopolskie",
    "latitude": 52.40833,
    "longitude": 16.99361,
    "timezone": "Europe/Warsaw"
  }
]
```

#### `GET /api/weather/current`
Parametry query:
- `lat` (wymagany, `-90` do `90`),
- `lon` (wymagany, `-180` do `180`).

**Zapytanie:**
```http
GET /api/weather/current?lat=52.2297&lon=21.0122 HTTP/1.1
```

**Odpowiedź `200 OK`:**
```json
{
  "latitude": 52.2297,
  "longitude": 21.0122,
  "recorded_at": "2026-12-22T18:00:00",
  "record_type": "current",
  "temperature_c": 2.4,
  "precipitation_mm": 0.0,
  "wind_speed_kmh": 12.6,
  "cloud_cover_pct": 75,
  "weather_code": 3
}
```

#### `GET /api/weather/forecast`
Parametry query:
- `lat` (wymagany, `-90` do `90`),
- `lon` (wymagany, `-180` do `180`),
- `days` (opcjonalny, domyślnie `7`, zakres `1–16`).

**Zapytanie:**
```http
GET /api/weather/forecast?lat=52.2297&lon=21.0122&days=3 HTTP/1.1
```

**Odpowiedź `200 OK`:**
```json
{
  "latitude": 52.2297,
  "longitude": 21.0122,
  "days": [
    {
      "date": "2026-12-22",
      "temp_min_c": -1.2,
      "temp_max_c": 3.5,
      "precipitation_mm": 0.4,
      "wind_speed_kmh": 16.2,
      "weather_code": 3
    },
    {
      "date": "2026-12-23",
      "temp_min_c": -2.5,
      "temp_max_c": 1.8,
      "precipitation_mm": 0.0,
      "wind_speed_kmh": 11.4,
      "weather_code": 2
    },
    {
      "date": "2026-12-24",
      "temp_min_c": -0.8,
      "temp_max_c": 2.9,
      "precipitation_mm": 2.1,
      "wind_speed_kmh": 19.7,
      "weather_code": 61
    }
  ]
}
```

---

### 3.3. Lokalizacje (`/api/locations`)

#### `POST /api/locations`
**Zapytanie:**
```http
POST /api/locations HTTP/1.1
Content-Type: application/json

{
  "name": "Warszawa",
  "country": "Polska",
  "admin1": "Mazowieckie",
  "latitude": 52.2297,
  "longitude": 21.0122,
  "timezone": "Europe/Warsaw",
  "is_favorite": true,
  "notes": "Stolica — punkt odniesienia do treningów"
}
```

**Odpowiedź `201 Created`:**
```json
{
  "name": "Warszawa",
  "country": "Polska",
  "admin1": "Mazowieckie",
  "latitude": 52.2297,
  "longitude": 21.0122,
  "timezone": "Europe/Warsaw",
  "is_favorite": true,
  "notes": "Stolica — punkt odniesienia do treningów",
  "id": 1,
  "created_at": "2026-12-22T17:30:00.123456Z"
}
```

#### `GET /api/locations`
Opcjonalne filtry query:
- `search` — wyszukiwanie bez rozróżniania wielkości liter w polach `name`, `country`, `admin1`,
- `country` — filtrowanie po kraju (dopasowanie częściowe, bez rozróżniania wielkości liter),
- `is_favorite` — `true` lub `false`.

**Zapytanie:**
```http
GET /api/locations?search=War&is_favorite=true HTTP/1.1
```

**Odpowiedź `200 OK`:**
```json
[
  {
    "name": "Warszawa",
    "country": "Polska",
    "admin1": "Mazowieckie",
    "latitude": 52.2297,
    "longitude": 21.0122,
    "timezone": "Europe/Warsaw",
    "is_favorite": true,
    "notes": "Stolica — punkt odniesienia do treningów",
    "id": 1,
    "created_at": "2026-12-22T17:30:00.123456Z"
  }
]
```

#### `GET /api/locations/{location_id}`
**Zapytanie:**
```http
GET /api/locations/1 HTTP/1.1
```
**Odpowiedź:** `200 OK` (obiekt lokalizacji jak wyżej) lub `404 Not Found`.

#### `PATCH /api/locations/{location_id}`
**Zapytanie:**
```http
PATCH /api/locations/1 HTTP/1.1
Content-Type: application/json

{
  "is_favorite": false,
  "notes": "Zaktualizowana notatka"
}
```

**Odpowiedź `200 OK`:**
```json
{
  "name": "Warszawa",
  "country": "Polska",
  "admin1": "Mazowieckie",
  "latitude": 52.2297,
  "longitude": 21.0122,
  "timezone": "Europe/Warsaw",
  "is_favorite": false,
  "notes": "Zaktualizowana notatka",
  "id": 1,
  "created_at": "2026-12-22T17:30:00.123456Z"
}
```

#### `DELETE /api/locations/{location_id}`
**Zapytanie:**
```http
DELETE /api/locations/1 HTTP/1.1
```
**Odpowiedź:** `204 No Content` (puste ciało odpowiedzi). Usunięcie lokalizacji **kaskadowo usuwa** wszystkie powiązane z nią rekordy w tabelach `weather_records` oraz `weather_reports`.

---

### 3.4. Rekordy pogodowe (`/api/weather-records`)

Dozwolone wartości pola `record_type`: `"current"`, `"historical"`, `"forecast"`.

#### `POST /api/weather-records`
**Zapytanie:**
```http
POST /api/weather-records HTTP/1.1
Content-Type: application/json

{
  "location_id": 1,
  "recorded_at": "2026-12-22T12:00:00Z",
  "record_type": "current",
  "temperature_c": 4.5,
  "temp_min_c": 1.0,
  "temp_max_c": 6.0,
  "precipitation_mm": 0.2,
  "wind_speed_kmh": 14.3,
  "cloud_cover_pct": 65,
  "weather_code": 3
}
```

**Odpowiedź `201 Created`:**
```json
{
  "recorded_at": "2026-12-22T12:00:00Z",
  "record_type": "current",
  "temperature_c": 4.5,
  "temp_min_c": 1.0,
  "temp_max_c": 6.0,
  "precipitation_mm": 0.2,
  "wind_speed_kmh": 14.3,
  "cloud_cover_pct": 65,
  "weather_code": 3,
  "id": 1,
  "location_id": 1,
  "fetched_at": "2026-12-22T17:32:10.654321Z"
}
```

#### `GET /api/weather-records`
Opcjonalne filtry query:
- `location_id` (int `> 0`),
- `record_type` (`current` | `historical` | `forecast`),
- `date_from`, `date_to` (znaczniki czasu ISO 8601),
- `limit` (domyślnie `100`, zakres `1–500`).

Wyniki sortowane są malejąco po `recorded_at`.

**Zapytanie:**
```http
GET /api/weather-records?location_id=1&record_type=current&limit=10 HTTP/1.1
```

**Odpowiedź `200 OK`:**
```json
[
  {
    "recorded_at": "2026-12-22T12:00:00Z",
    "record_type": "current",
    "temperature_c": 4.5,
    "temp_min_c": 1.0,
    "temp_max_c": 6.0,
    "precipitation_mm": 0.2,
    "wind_speed_kmh": 14.3,
    "cloud_cover_pct": 65,
    "weather_code": 3,
    "id": 1,
    "location_id": 1,
    "fetched_at": "2026-12-22T17:32:10.654321Z"
  }
]
```

#### `GET /api/weather-records/{record_id}`
Zwraca obiekt rekordu (`200 OK`) lub `404 Not Found`.

#### `PATCH /api/weather-records/{record_id}`
**Zapytanie:**
```http
PATCH /api/weather-records/1 HTTP/1.1
Content-Type: application/json

{
  "temperature_c": 5.2,
  "record_type": "historical"
}
```
**Odpowiedź:** `200 OK` (zaktualizowany rekord), `404 Not Found` lub `422 Unprocessable Content` (np. gdy wynikowo `temp_min_c > temp_max_c`).

#### `DELETE /api/weather-records/{record_id}`
**Odpowiedź:** `204 No Content` lub `404 Not Found`.

---

### 3.5. Aktywności (`/api/activities`)

#### `POST /api/activities`
**Zapytanie:**
```http
POST /api/activities HTTP/1.1
Content-Type: application/json

{
  "name": "Bieganie",
  "description": "Trening biegowy na zewnątrz",
  "min_temp_c": 5.0,
  "max_temp_c": 22.0,
  "max_precipitation_mm": 0.5,
  "max_wind_speed_kmh": 25.0,
  "max_cloud_cover_pct": 90
}
```

**Odpowiedź `201 Created`:**
```json
{
  "name": "Bieganie",
  "description": "Trening biegowy na zewnątrz",
  "min_temp_c": 5.0,
  "max_temp_c": 22.0,
  "max_precipitation_mm": 0.5,
  "max_wind_speed_kmh": 25.0,
  "max_cloud_cover_pct": 90,
  "id": 1,
  "created_at": "2026-12-22T17:35:00.111222Z"
}
```

#### `GET /api/activities`
Opcjonalny filtr `search` (bez rozróżniania wielkości liter w `name` i `description`). Wyniki sortowane alfabetycznie po `name`.

**Zapytanie:**
```http
GET /api/activities?search=bieg HTTP/1.1
```

**Odpowiedź `200 OK`:**
```json
[
  {
    "name": "Bieganie",
    "description": "Trening biegowy na zewnątrz",
    "min_temp_c": 5.0,
    "max_temp_c": 22.0,
    "max_precipitation_mm": 0.5,
    "max_wind_speed_kmh": 25.0,
    "max_cloud_cover_pct": 90,
    "id": 1,
    "created_at": "2026-12-22T17:35:00.111222Z"
  }
]
```

#### `GET /api/activities/{activity_id}`
Zwraca obiekt aktywności (`200 OK`) lub `404 Not Found`.

#### `PUT /api/activities/{activity_id}` (pełna aktualizacja)
**Zapytanie:**
```http
PUT /api/activities/1 HTTP/1.1
Content-Type: application/json

{
  "name": "Bieganie",
  "description": "Trening interwałowy i wybieganie",
  "min_temp_c": 6.0,
  "max_temp_c": 21.0,
  "max_precipitation_mm": 0.2,
  "max_wind_speed_kmh": 20.0,
  "max_cloud_cover_pct": 85
}
```
**Odpowiedź:** `200 OK` (zaktualizowany obiekt), `404 Not Found`, `409 Conflict` lub `422 Unprocessable Content`.

#### `PATCH /api/activities/{activity_id}` (częściowa aktualizacja)
**Zapytanie:**
```http
PATCH /api/activities/1 HTTP/1.1
Content-Type: application/json

{
  "max_temp_c": 24.0
}
```
**Odpowiedź:** `200 OK`, `404 Not Found`, `409 Conflict` lub `422 Unprocessable Content` (gdy wynikowo `min_temp_c > max_temp_c`).

#### `DELETE /api/activities/{activity_id}`
**Odpowiedź:** `204 No Content` lub `404 Not Found`.

---

### 3.6. Raporty pogodowe (`/api/reports`)

#### `POST /api/reports`
**Zapytanie:**
```http
POST /api/reports HTTP/1.1
Content-Type: application/json

{
  "location_id": 1,
  "title": "Podsumowanie tygodnia",
  "date_from": "2026-12-15",
  "date_to": "2026-12-22",
  "avg_temp_c": 2.5,
  "min_temp_c": -1.0,
  "max_temp_c": 6.0,
  "total_precipitation_mm": 8.4,
  "avg_wind_speed_kmh": 15.0,
  "avg_cloud_cover_pct": 70.0,
  "summary_text": "Umiarkowane temperatury i niewielkie opady."
}
```

**Odpowiedź `201 Created`:**
```json
{
  "title": "Podsumowanie tygodnia",
  "date_from": "2026-12-15",
  "date_to": "2026-12-22",
  "avg_temp_c": 2.5,
  "min_temp_c": -1.0,
  "max_temp_c": 6.0,
  "total_precipitation_mm": 8.4,
  "avg_wind_speed_kmh": 15.0,
  "avg_cloud_cover_pct": 70.0,
  "summary_text": "Umiarkowane temperatury i niewielkie opady.",
  "location_id": 1,
  "id": 1,
  "created_at": "2026-12-22T17:40:00.333444Z"
}
```

#### `GET /api/reports`
Opcjonalny filtr query: `location_id` (int `> 0`). Wyniki sortowane malejąco po `created_at`.

**Zapytanie:**
```http
GET /api/reports?location_id=1 HTTP/1.1
```
**Odpowiedź:** `200 OK` (tablica obiektów raportów jak wyżej).

#### `GET /api/reports/{report_id}`
**Odpowiedź:** `200 OK` lub `404 Not Found`.

#### `DELETE /api/reports/{report_id}`
**Odpowiedź:** `204 No Content` lub `404 Not Found`.

---

## 4. Walidacja danych i przykłady odpowiedzi błędów HTTP

### 4.1. Najważniejsze reguły walidacji (Pydantic v2)
- Współrzędne geograficzne: `latitude` w przedziale `[-90, 90]`, `longitude` w przedziale `[-180, 180]`.
- Temperatury:
  - dla `weather_records`: `[-100, 70]` °C oraz `temp_min_c <= temp_max_c` (również sprawdzane względem zapisanego rekordu przy `PATCH`),
  - dla `activities`: `[-60, 60]` °C oraz `min_temp_c <= max_temp_c` (również przy `PATCH`).
- Opady i wiatr: `precipitation_mm >= 0`, `wind_speed_kmh >= 0`, `max_precipitation_mm >= 0`, `max_wind_speed_kmh >= 0`, `total_precipitation_mm >= 0`, `avg_wind_speed_kmh >= 0`.
- Zachmurzenie: `cloud_cover_pct`, `max_cloud_cover_pct`, `avg_cloud_cover_pct` w przedziale `[0, 100]`.
- Typ rekordu pogodowego (`record_type`): wyłącznie `"current"`, `"historical"` lub `"forecast"`.
- Zakres dat w raportach: `date_from <= date_to` oraz `min_temp_c <= max_temp_c`.

### 4.2. Przykładowe odpowiedzi błędów

**`404 Not Found` (nieistniejący zasób lub lokalizacja):**
```json
{
  "detail": "Nie znaleziono lokalizacji o id=9999."
}
```

**`409 Conflict` (naruszenie unikalności):**
```json
{
  "detail": "Lokalizacja o podanych współrzędnych już istnieje."
}
```
lub dla aktywności:
```json
{
  "detail": "Aktywność o tej nazwie już istnieje."
}
```

**`422 Unprocessable Content` (błąd walidacji Pydantic):**
```json
{
  "detail": [
    {
      "type": "less_than_equal",
      "loc": ["body", "latitude"],
      "msg": "Input should be less than or equal to 90",
      "input": 120.0,
      "ctx": {
        "le": 90.0
      }
    }
  ]
}
```

**`422 Unprocessable Content` (naruszenie spójności zakresu przy `PATCH`):**
```json
{
  "detail": "temp_min_c nie może być większe niż temp_max_c."
}
```

**`502 Bad Gateway` / `503 Service Unavailable` (błąd lub timeout Open-Meteo):**
```json
{
  "detail": "Przekroczono czas oczekiwania na odpowiedź z Open-Meteo."
}
```

---

## 5. Uruchomienie i testowanie API (Swagger UI)

### Uruchomienie lokalnie (PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Weryfikacja w Swagger UI
1. Otwórz `http://127.0.0.1:8000/docs`.
2. Przetestuj kolejno:
   - `GET /api/health` → potwierdzenie działania backendu (`200`).
   - `GET /api/weather/search`, `/current`, `/forecast` → sprawdzenie pobierania danych z Open-Meteo (`200`).
   - `POST /api/locations` → dodaj miasto, zanotuj zwrócone `id`.
   - `POST /api/weather-records`, `POST /api/activities`, `POST /api/reports` → zapisz rekordy w bazie SQLite (`201`).
   - `GET` z parametrami filtrów, `PATCH` / `PUT` (`200`) oraz błędne dane (np. `latitude: 120` → `422`, duplikat → `409`, `id: 9999` → `404`).
   - `DELETE /api/locations/{id}` (`204`) → sprawdź, że powiązane `weather_records` i `weather_reports` zostały usunięte kaskadowo.
