# Etap 1 — Analiza wymagań i projekt aplikacji (WeatherWise)

**Przedmiot:** Programowanie aplikacji webowych w Pythonie (Data Science — Pracownia specjalistyczna)  
**Temat 4:** WeatherWise — aplikacja do analizy pogody i planowania aktywności  
**Docelowy poziom realizacji:** Ocena 5.0 (funkcjonalności podstawowe, rozszerzone oraz moduł Data Science)

---

## 1. Cel projektu

**WeatherWise** to aplikacja webowa w architekturze klient-serwer umożliwiająca wyszukiwanie lokalizacji, przeglądanie bieżącej pogody oraz prognoz wielodniowych, porównywanie warunków między wybranymi miejscami, gromadzenie historii pomiarów oraz planowanie aktywności na podstawie zdefiniowanych preferencji pogodowych i analiz Data Science.

---

## 2. Użytkownicy i ich potrzeby

1. **Osoba aktywna fizycznie** (np. biegacz, rowerzysta, miłośnik trekkingu)
   - Potrzebuje szybkiego podglądu temperatury, opadów, prędkości wiatru i zachmurzenia na najbliższe dni.
   - Chce zdefiniować własne aktywności i progi pogodowe (np. „Bieganie: 5–22 °C, wiatr ≤ 25 km/h, brak opadów”) oraz otrzymywać czytelne rekomendacje, kiedy warunki są optymalne.
2. **Podróżnik / turysta**
   - Potrzebuje wyszukać dowolne miasto, zapisać ulubione lokalizacje z notatką i porównać warunki pogodowe w kilku miejscach jednocześnie, aby wybrać najlepszy kierunek wyjazdu.
3. **Użytkownik analizujący dane pogodowe (Data Science)**
   - Chce gromadzić historię danych pogodowych dla zapisanych lokalizacji, oglądać wykresy zmian parametrów, generować podsumowania okresowe (raporty) oraz sprawdzać analizę trendów, prognozę statystyczną/ML i klasyfikację warunków pod wybrane aktywności.

---

## 3. Zakres funkcjonalny (cel: ocena 5.0)

### 3.1. Funkcjonalności podstawowe (poziom 3.0)
- Wyszukiwanie miejscowości i lokalizacji (geocoding przez zewnętrzne API).
- Pobieranie i prezentowanie aktualnych danych pogodowych z zewnętrznego API (temperatura, opady, wiatr, zachmurzenie).
- Prezentowanie wielodniowej prognozy pogody.
- Zarządzanie listą ulubionych lokalizacji (pełne operacje CRUD + wyszukiwanie i filtrowanie).
- Porównywanie bieżących i prognozowanych warunków pogodowych dla kilku wybranych lokalizacji jednocześnie.
- Formularze po stronie frontendu z walidacją danych po stronie klienta i backendu oraz obsługą błędów HTTP.

### 3.2. Funkcjonalności rozszerzone (poziom 4.0)
- Zapisywanie historii pobranych danych pogodowych w relacyjnej bazie danych.
- Dashboard oraz interaktywne wykresy zmian temperatury, opadów i prędkości wiatru (Chart.js).
- Definiowanie własnych aktywności i preferowanych warunków pogodowych (CRUD + walidacja zakresów).
- Automatyczne generowanie rekomendacji dotyczących aktywności na podstawie prognozy pogody.
- Tworzenie, zapisywanie i przeglądanie zestawień oraz raportów pogodowych dla wybranych lokalizacji i zakresów dat.
- Spójna obsługa wyjątków (np. niedostępność zewnętrznego API, brak danych, błędne parametry) oraz kompletna dokumentacja API (Swagger UI / OpenAPI).

### 3.3. Element Data Science (poziom 5.0)
Element Data Science będzie udostępniony jako usługi backendowe (`/api/analytics/...`), a jego wyniki wraz z krótką interpretacją będą prezentowane bezpośrednio w interfejsie aplikacji:
1. **Analiza historycznych danych pogodowych i identyfikacja trendów** (`pandas`, `numpy`)
   - Wyliczanie statystyk opisowych (średnia, odchylenie standardowe, minimum, maksimum, suma opadów), średniej kroczącej temperatury oraz liniowego trendu zmian w zadanym oknie czasowym.
   - Identyfikacja dni odstających / ekstremalnych (np. silny wiatr, intensywne opady, anomalie temperaturowe).
2. **Prognozowanie wybranego parametru pogodowego** (`scikit-learn`)
   - Prognozowanie średniej temperatury dobowej na kolejne dni na podstawie zgromadzonych danych historycznych (regresja liniowa / Ridge z cechami czasowymi i opóźnieniami `lag`), wraz z metrykami jakości (`MAE`, `R²`) i jawną interpretacją (ćwiczenie analityczne, nie prognoza meteorologiczna o jakości operacyjnej).
3. **Klasyfikacja warunków pogodowych pod kątem realizacji aktywności** (`scikit-learn`)
   - Klasyfikacja prognozowanych dni do klas przydatności (`Idealne`, `Akceptowalne`, `Niekorzystne`) dla wybranej aktywności z podaniem oceny pewności modelu oraz czynników decydujących o klasyfikacji.

---

## 4. Wybór technologii i uzasadnienie

| Warstwa | Wybrane rozwiązanie | Uzasadnienie |
| --- | --- | --- |
| **Backend i API** | **FastAPI + Pydantic** | Bardzo czytelna składnia, automatyczna walidacja danych wejściowych/wyjściowych, wbudowana dokumentacja Swagger UI (`/docs`) i OpenAPI, natywna obsługa JSON i kodów HTTP. |
| **Baza danych i ORM** | **SQLite + SQLAlchemy ORM** | Relacyjna baza danych w jednym pliku — zero zewnętrznej konfiguracji u członków zespołu i prowadzącego, pełne mapowanie obiektowo-relacyjne i łatwa migracja np. do PostgreSQL. |
| **Zewnętrzne API** | **Open-Meteo** (Geocoding, Forecast, Archive) | Darmowe, niezawodne API niewymagające klucza API, zwracające komplet parametrów (temperatura, opady, wiatr, zachmurzenie) zarówno dla prognoz, jak i historii. |
| **Frontend** | **HTML5 + CSS + Bootstrap 5 + Vanilla JS (`fetch()`) + Chart.js** | Prosta, lekka warstwa kliencka bez ciężkiego procesu budowania, w pełni zgodna z wymaganiami przedmiotu, łatwa komunikacja z REST API oraz czytelne wykresy w Chart.js. |
| **Data Science** | **pandas + NumPy + scikit-learn** | Standardowe biblioteki analityczne w Pythonie do przetwarzania szeregów czasowych, regresji i klasyfikacji. |

---

## 5. Zespół i organizacja pracy

**Skład zespołu:** Paweł, Filip, Daniel, Maciek.

> **Uwaga:** Szczegółowy podział obowiązków między członkami zespołu zostanie ustalony na kolejnym etapie prac. Na obecnym etapie dokumentacja ma charakter ogólny i definiuje główne obszary prac projektowych:
> - Backend, konfiguracja bazy danych i modele ORM,
> - Integracja z zewnętrznym API pogodowym (Open-Meteo) i logika biznesowa,
> - Frontend (widoki HTML/Bootstrap, komunikacja `fetch()`, wykresy Chart.js),
> - Moduł Data Science (analiza trendów, prognozowanie, klasyfikacja aktywności),
> - Testy API, dokumentacja projektu i prezentacja końcowa.

---

## 6. Wstępny schemat bazy danych

Baza relacyjna składa się z 4 głównych tabel: `locations`, `weather_records`, `activities` oraz `weather_reports`.

```mermaid
erDiagram
    LOCATIONS ||--o{ WEATHER_RECORDS : "posiada historię i prognozy"
    LOCATIONS ||--o{ WEATHER_REPORTS : "posiada raporty"

    LOCATIONS {
        int id PK
        string name "NOT NULL"
        string country "NOT NULL"
        string admin1 "NULL"
        float latitude "NOT NULL"
        float longitude "NOT NULL"
        string timezone "default 'auto'"
        bool is_favorite "default true"
        text notes "NULL"
        datetime created_at "NOT NULL"
    }

    WEATHER_RECORDS {
        int id PK
        int location_id FK "ON DELETE CASCADE"
        datetime recorded_at "NOT NULL, INDEX"
        string record_type "current | historical | forecast"
        float temperature_c "NOT NULL"
        float temp_min_c "NULL"
        float temp_max_c "NULL"
        float precipitation_mm "default 0.0"
        float wind_speed_kmh "default 0.0"
        int cloud_cover_pct "0..100"
        int weather_code "NULL (WMO)"
        datetime fetched_at "NOT NULL"
    }

    ACTIVITIES {
        int id PK
        string name "UNIQUE, NOT NULL"
        text description "NULL"
        float min_temp_c "NOT NULL"
        float max_temp_c "NOT NULL"
        float max_precipitation_mm "NOT NULL"
        float max_wind_speed_kmh "NOT NULL"
        int max_cloud_cover_pct "0..100"
        datetime created_at "NOT NULL"
    }

    WEATHER_REPORTS {
        int id PK
        int location_id FK "ON DELETE CASCADE"
        string title "NOT NULL"
        date date_from "NOT NULL"
        date date_to "NOT NULL"
        float avg_temp_c "NOT NULL"
        float min_temp_c "NOT NULL"
        float max_temp_c "NOT NULL"
        float total_precipitation_mm "NOT NULL"
        float avg_wind_speed_kmh "NOT NULL"
        float avg_cloud_cover_pct "NOT NULL"
        text summary_text "NOT NULL"
        datetime created_at "NOT NULL"
    }
```

### Opis tabel i kluczowych ograniczeń
- **`locations`** — zapisane lokalizacje użytkowników (m.in. ulubione miasta z notatkami). Unikalność pary `(latitude, longitude)` zapobiega dublowaniu tego samego miejsca.
- **`weather_records`** — pojedyncze punkty danych pogodowych (bieżące, prognozowane i historyczne) powiązane relacją `1:N` z `locations` (`ON DELETE CASCADE`). Indeksy na `(location_id, recorded_at, record_type)` przyspieszają pobieranie historii i wykresów.
- **`activities`** — słownik aktywności z progami pogodowymi definiowanymi przez użytkownika (np. `min_temp_c <= max_temp_c`, `max_cloud_cover_pct` z przedziału `0–100`, wartości opadów i wiatru `>= 0`). Wykorzystywana przez silnik rekomendacji i klasyfikacji względem danych z `weather_records` / prognozy.
- **`weather_reports`** — zapisane zestawienia i raporty pogodowe dla wybranej lokalizacji oraz przedziału dat `[date_from, date_to]` (`date_from <= date_to`).

---

## 7. Projekt podstawowych i rozszerzonych endpointów REST API

Wszystkie endpointy zwracają dane w formacie `application/json`, wykorzystują walidację Pydantic oraz standardowe kody statusu HTTP (`200`, `201`, `204`, `400`, `404`, `409`, `422`, `502`/`503`).

### 7.1. System
| Metoda | Ścieżka | Opis | Planowany etap |
| --- | --- | --- | --- |
| `GET` | `/api/health` | Sprawdzenie stanu działania API (status, wersja, bieżący etap) | Etap 1 / 2 |

### 7.2. Pogoda i wyszukiwanie (integracja z Open-Meteo)
| Metoda | Ścieżka | Opis | Planowany etap |
| --- | --- | --- | --- |
| `GET` | `/api/weather/search?query=...` | Wyszukiwanie miejscowości i zwrócenie kandydatów (nazwa, kraj, współrzędne) | Etap 2–3 |
| `GET` | `/api/weather/current?lat=...&lon=...` | Pobranie aktualnych warunków pogodowych (temp., opady, wiatr, zachmurzenie) | Etap 2–3 |
| `GET` | `/api/weather/forecast?lat=...&lon=...&days=7` | Pobranie wielodniowej prognozy pogody | Etap 2–3 |
| `GET` | `/api/weather/compare?location_ids=1,2,3` | Porównanie warunków pogodowych dla wybranych zapisanych lokalizacji | Etap 3 |

### 7.3. Lokalizacje / Ulubione (CRUD + filtrowanie)
| Metoda | Ścieżka | Opis | Planowany etap |
| --- | --- | --- | --- |
| `GET` | `/api/locations?search=...&favorite=...` | Lista lokalizacji z wyszukiwaniem po nazwie/kraju i filtrowaniem ulubionych | Etap 2–3 |
| `POST` | `/api/locations` | Dodanie nowej lokalizacji (np. do ulubionych) | Etap 2–3 |
| `GET` | `/api/locations/{id}` | Szczegóły pojedynczej lokalizacji | Etap 2–3 |
| `PATCH` | `/api/locations/{id}` | Aktualizacja lokalizacji (np. zmiana flagi ulubionej, notatki) | Etap 3 |
| `DELETE` | `/api/locations/{id}` | Usunięcie lokalizacji wraz z powiązaną historią i raportami | Etap 3 |
| `POST` | `/api/locations/{id}/refresh` | Odświeżenie bieżącej pogody i zapis rekordu w bazie | Etap 3 |

### 7.4. Historia pogody (rozszerzone — Etap 5)
| Metoda | Ścieżka | Opis | Planowany etap |
| --- | --- | --- | --- |
| `GET` | `/api/locations/{id}/history?date_from=...&date_to=...` | Pobranie zapisanej historii pogody do tabel i wykresów | Etap 5 |
| `POST` | `/api/locations/{id}/history/sync?days=30` | Pobranie danych historycznych z Open-Meteo Archive i zapis do bazy | Etap 5 |

### 7.5. Aktywności, rekomendacje i raporty (rozszerzone — Etap 5)
| Metoda | Ścieżka | Opis | Planowany etap |
| --- | --- | --- | --- |
| `GET` | `/api/activities` | Lista zdefiniowanych aktywności i ich preferowanych warunków | Etap 5 |
| `POST` | `/api/activities` | Dodanie nowej aktywności z warunkami pogodowymi | Etap 5 |
| `GET` | `/api/activities/{id}` | Szczegóły wybranej aktywności | Etap 5 |
| `PUT` | `/api/activities/{id}` | Edycja parametrów aktywności | Etap 5 |
| `DELETE` | `/api/activities/{id}` | Usunięcie aktywności | Etap 5 |
| `GET` | `/api/recommendations?location_id=...&days=7` | Generowanie rekomendacji aktywności na podstawie prognozy pogody | Etap 5 |
| `GET` | `/api/reports?location_id=...` | Lista zapisanych raportów pogodowych | Etap 5 |
| `POST` | `/api/reports` | Wygenerowanie i zapisanie raportu dla lokalizacji i zakresu dat | Etap 5 |
| `GET` | `/api/reports/{id}` | Szczegóły zapisanego raportu | Etap 5 |
| `DELETE` | `/api/reports/{id}` | Usunięcie raportu | Etap 5 |

### 7.6. Moduł Data Science (ocena 5.0 — Etap 5)
| Metoda | Ścieżka | Opis | Planowany etap |
| --- | --- | --- | --- |
| `GET` | `/api/analytics/trends?location_id=...&days=30` | Statystyki opisowe, średnia krocząca, trend temperatury i dni ekstremalne | Etap 5 |
| `GET` | `/api/analytics/forecast?location_id=...&horizon=7` | Prognozowanie temperatury na podstawie historii (`scikit-learn` + metryki) | Etap 5 |
| `GET` | `/api/analytics/classify-activities?location_id=...&activity_id=...` | Klasyfikacja warunków pogodowych pod aktywność wraz z interpretacją | Etap 5 |

---

## 8. Szkielet architektury aplikacji

```text
AWP_projekt/
├── app/
│   ├── __init__.py
│   ├── main.py              # Punkt wejścia FastAPI, routing i dokumentacja OpenAPI
│   ├── config.py            # Konfiguracja aplikacji i adresy API Open-Meteo
│   ├── database.py          # Konfiguracja SQLAlchemy i sesji SQLite (Etap 2)
│   ├── models/              # Modele ORM SQLAlchemy (Etap 2+)
│   ├── schemas/             # Schematy walidacji Pydantic (Etap 2+)
│   ├── routers/             # Endpointy REST API (Etap 1+: health.py)
│   ├── services/            # Integracja z Open-Meteo i logika biznesowa (Etap 2+)
│   └── analytics/           # Moduł Data Science: pandas/numpy/scikit-learn (Etap 5)
├── frontend/
│   └── index.html           # Interfejs webowy HTML/CSS/Bootstrap/JS + Chart.js (Etap 4+)
├── docs/
│   └── etap1_projekt_aplikacji.md
├── tests/                   # Testy automatyczne API i logiki (Etap 2+)
├── .gitignore
├── requirements.txt
└── README.md
```
