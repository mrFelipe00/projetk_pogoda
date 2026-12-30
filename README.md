# WeatherWise — aplikacja do analizy pogody i planowania aktywności

Projekt zaliczeniowy z przedmiotu **Programowanie aplikacji webowych w Pythonie** (kierunek: *Data Science — Pracownia specjalistyczna*).  
**Temat 4:** WeatherWise — aplikacja webowa w architekturze klient-serwer umożliwiająca przeglądanie i analizowanie danych pogodowych, porównywanie lokalizacji oraz planowanie aktywności na podstawie prognoz i metod Data Science.

**Docelowy poziom projektu:** **ocena 5.0** (realizacja wszystkich wymagań podstawowych, rozszerzonych oraz modułu Data Science dostępnego przez REST API i prezentowanego w interfejsie).

---

## Zespół projektowy

- **Paweł**
- **Filip**
- **Daniel**
- **Maciek**

> Szczegółowy podział obowiązków między członkami zespołu:

## Zespół projektowy i podział obowiązków

- **Paweł** — Backend, konfiguracja bazy danych i modele ORM
- **Filip** — Integracja z zewnętrznym API pogodowym (Open-Meteo) i logika biznesowa
- **Daniel** — Frontend (widoki HTML/Bootstrap, komunikacja `fetch()`, wykresy Chart.js)
- **Maciek** — Moduł Data Science (analiza trendów, prognozowanie, klasyfikacja aktywności)
- **Wspólnie** — Testy API, dokumentacja projektu i prezentacja końcowa

## Plan i status realizacji (Harmonogram)

Projekt realizowany jest etapowo zgodnie z harmonogramem przedmiotu:

| Etap | Nazwa etapu | Zakres główny | Oczekiwany rezultat | Status |
| --- | --- | --- | --- | --- |
| **Etap 1** | Analiza wymagań i projekt aplikacji | Wybór tematu i funkcji (pod 5.0), określenie użytkowników, wybór stacku, projekt bazy danych i endpointów API, inicjalizacja repozytorium i szkieletu | Opis projektu, wstępny schemat bazy danych, lista endpointów i szkielet aplikacji | ✅ Zrealizowany |
| **Etap 2** | Implementacja backendu i bazy danych | Konfiguracja środowiska, SQLAlchemy + SQLite, modele ORM, podstawowe endpointy API, walidacja Pydantic, testy w Swagger UI | Działający backend z bazą danych i podstawowymi endpointami | ✅ Zrealizowany |
| **Etap 3** | Implementacja podstawowych funkcjonalności | Pełny CRUD lokalizacji, wyszukiwanie i filtrowanie, integracja Open-Meteo (bieżąca pogoda, prognoza, porównanie), obsługa błędów i kodów HTTP | Backend realizujący wszystkie funkcjonalności podstawowe | ✅ Zrealizowany |
| **Etap 4** | Implementacja frontendu i integracja | Struktura stron HTML/CSS/Bootstrap 5, formularze, tabele, widoki szczegółowe, komunikacja z API przez `fetch()`, komunikaty błędów | Działająca aplikacja webowa w przeglądarce dla funkcji podstawowych | ⏳ Zaplanowany |
| **Etap 5** | Rozszerzenie funkcjonalności i elementy Data Science | Historia pogody, dashboard i wykresy (Chart.js), własne aktywności i rekomendacje, raporty pogodowe oraz moduł Data Science (`/api/analytics/...`) | Pełna aplikacja z funkcjami rozszerzonymi i działającym elementem Data Science (5.0) | ⏳ Zaplanowany |
| **Etap 6** | Końcowe szlify i przygotowanie prezentacji | Poprawki błędów, dopracowanie UX/UI, testy całości API, uzupełnienie dokumentacji, porządki w repozytorium i prezentacja | Kompletna aplikacja gotowa do prezentacji i oceny | ⏳ Zaplanowany |

---

## Co zostało wykonane w Etapie 1

- Zdefiniowano cel projektu, grupy użytkowników oraz pełny zakres funkcjonalny (poziomy 3.0, 4.0 i 5.0).
- Wybrano i uzasadniono stos technologiczny.
- Zaprojektowano wstępny relacyjny schemat bazy danych (4 tabele: `locations`, `weather_records`, `activities`, `weather_reports` wraz z diagramem ER).
- Zaprojektowano pełną listę endpointów REST API z podziałem na etapy realizacji.
- Utworzono dokumentację projektową etapu: [`docs/etap1_projekt_aplikacji.md`](docs/etap1_projekt_aplikacji.md).
- Przygotowano szkielet aplikacji (`app/`, `frontend/`, `tests/`, `requirements.txt`, `.gitignore`) oraz podpięto zdalne repozytorium GitHub.

## Co zostało wykonane w Etapie 2

- **Integracja z Open-Meteo (Filip):** serwis [`app/services/weather_service.py`](app/services/weather_service.py), schematy [`app/schemas/weather.py`](app/schemas/weather.py) oraz router [`app/routers/weather.py`](app/routers/weather.py) (`/api/weather/search`, `/api/weather/current`, `/api/weather/forecast`).
- **Baza danych i CRUD (Paweł):** konfiguracja SQLite + SQLAlchemy 2.x w [`app/database.py`](app/database.py) (z `PRAGMA foreign_keys=ON`, `get_db()` oraz `init_db()` przy starcie), 4 modele ORM (`Location`, `WeatherRecord`, `Activity`, `WeatherReport`), schematy walidacji Pydantic oraz routery CRUD dla `/api/locations`, `/api/weather-records`, `/api/activities` i `/api/reports` podpięte w [`app/main.py`](app/main.py).
- **Dokumentacja API na CEZ:** kompletny wykaz endpointów (13 ścieżek / 25 operacji HTTP) wraz z przykładami zapytań, odpowiedzi JSON i kodów błędów w [`docs/etap2_dokumentacja_api.md`](docs/etap2_dokumentacja_api.md).

## Co zostało wykonane w Etapie 3

- **Moduł pogodowy — logika biznesowa i testy pogodowe (Filip, PR #5):**
  - `POST /api/weather/locations/{location_id}/sync` — pobieranie aktualnej pogody z Open-Meteo dla zapisanej lokalizacji i zapis rekordu w `weather_records` (`201`, `404`, `502`/`503`).
  - `GET /api/weather/compare?location_ids=...` — równoległe porównanie aktualnej pogody dla 2–10 lokalizacji (`asyncio.gather`, pojedyncze zapytanie SQL `IN` bez problemu N+1) z wyznaczeniem lokalizacji najcieplejszej, najchłodniejszej, najbardziej wietrznej i różnicy temperatur (`200`, `404`, `422`).
  - Testy automatyczne endpointów pogodowych w [`tests/test_weather.py`](tests/test_weather.py) (3 testy `pytest`).
- **Testy CRUD, filtrowania i walidacji (Paweł, PR #6):**
  - Izolowana konfiguracja testowa SQLite w pamięci (`PRAGMA foreign_keys=ON`) w [`tests/conftest.py`](tests/conftest.py).
  - 70 testów automatycznych w [`tests/test_locations.py`](tests/test_locations.py), [`tests/test_weather_records.py`](tests/test_weather_records.py), [`tests/test_activities.py`](tests/test_activities.py) i [`tests/test_reports.py`](tests/test_reports.py) — weryfikacja pełnego CRUD, wyszukiwania/filtrowania, kodów błędów (`404`, `409`, `422`) oraz kaskadowego usuwania.
- **Weryfikacja i dokumentacja końcowa Etapu 3:** pełny pakiet **73 testów** (`pytest -v`) przechodzi na zmergowanym `main`, `APP_STAGE` zaktualizowano w [`app/config.py`](app/config.py), a kompletna dokumentacja Etapu 3 znajduje się w [`docs/etap3_podsumowanie.md`](docs/etap3_podsumowanie.md).

---

## Stos technologiczny

- **Backend:** FastAPI, Pydantic, Uvicorn
- **Baza danych i ORM:** SQLite, SQLAlchemy ORM
- **Klient HTTP / Zewnętrzne API:** `httpx` + **Open-Meteo** (Geocoding, Forecast, Archive — bez konieczności użycia klucza API)
- **Frontend:** HTML5, CSS3, Bootstrap 5, Vanilla JavaScript (`fetch()`), Chart.js
- **Data Science (Etap 5):** `pandas`, `numpy`, `scikit-learn` (analiza trendów, prognozowanie temperatury, klasyfikacja warunków pod aktywności)
- **Dokumentacja API:** automatyczny Swagger UI (`/docs`) i ReDoc (`/redoc`)

---

## Struktura projektu (stan po Etapie 3)

```text
AWP_projekt/
├── app/
│   ├── __init__.py
│   ├── main.py                  # Punkt wejścia FastAPI, lifespan (init_db) i rejestracja routerów
│   ├── config.py                # Stałe konfiguracyjne i adresy Open-Meteo
│   ├── database.py              # Silnik SQLAlchemy (SQLite), sesja get_db() i init_db()
│   ├── models/                  # Modele ORM: location, weather_record, activity, weather_report
│   ├── schemas/                 # Schematy Pydantic: weather, location, weather_record, activity, weather_report
│   ├── routers/                 # Routery API: health, weather, locations, weather_records, activities, reports
│   ├── services/                # Integracja z Open-Meteo i logika pogodowa (weather_service.py)
│   └── analytics/               # Moduł Data Science (Etap 5)
├── frontend/
│   └── index.html               # Szkielet widoku webowego (rozbudowa w Etapie 4–5)
├── docs/
│   ├── etap1_projekt_aplikacji.md
│   ├── etap2_dokumentacja_api.md
│   └── etap3_podsumowanie.md
├── tests/                       # Testy automatyczne pytest (conftest, CRUD zasobów, endpointy pogodowe)
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Konwencja pracy z Git i GitHub

Aby ułatwić współpracę zespołową oraz śledzenie postępów przez prowadzącego, przyjmujemy prostą i czytelną konwencję pracy z repozytorium:

1. **Branch `main`:**
   - Zawiera zawsze spójny i działający kod po zakończeniu danego etapu lub zaakceptowanej funkcjonalności.
   - Nie wprowadzamy dużych, niesprawdzonych zmian bezpośrednio na `main`.
2. **Branche robocze:**
   - Prace nad kolejnymi etapami lub zadaniami prowadzimy na osobnych branchach o czytelnych nazwach:
     - dla etapów: `etap-1-analiza-i-projekt`, `etap-2-backend-baza`, `etap-3-podstawowe-api`, itd.,
     - dla pojedynczych zadań: `feat/<krotki-opis>`, `fix/<krotki-opis>`, `docs/<krotki-opis>`.
3. **Pull Requesty (PR):**
   - Po ukończeniu etapu lub funkcji zakładamy **Pull Request** do `main` z krótkim opisem zmian i informacją, jak przetestować rezultat.
4. **Konwencja commitów (Conventional Commits):**
   - `feat:` — nowa funkcjonalność (np. `feat: dodanie modelu Location i migracji bazy`)
   - `fix:` — poprawka błędu (np. `fix: obsługa timeoutu przy zapytaniu do Open-Meteo`)
   - `docs:` — dokumentacja (np. `docs: aktualizacja README po Etapie 1`)
   - `refactor:` — refaktoryzacja bez zmiany działania
   - `test:` — testy automatyczne
   - `chore:` — konfiguracja, zależności, porządki

---

## Uruchomienie aplikacji i testów (stan po Etapie 3)

W PowerShell w katalogu głównym projektu:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Uruchomienie testów automatycznych:

```powershell
pytest -v
```

Po uruchomieniu serwera dostępne będą:
- Główny adres API: `http://127.0.0.1:8000/`
- Status API: `http://127.0.0.1:8000/api/health`
- Dokumentacja Swagger UI: `http://127.0.0.1:8000/docs`
- Dokumentacja ReDoc: `http://127.0.0.1:8000/redoc`
