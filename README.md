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
| **Etap 2** | Implementacja backendu i bazy danych | Konfiguracja środowiska, SQLAlchemy + SQLite, modele ORM, podstawowe endpointy API, walidacja Pydantic, testy w Swagger UI | Działający backend z bazą danych i podstawowymi endpointami | ⏳ Zaplanowany |
| **Etap 3** | Implementacja podstawowych funkcjonalności | Pełny CRUD lokalizacji, wyszukiwanie i filtrowanie, integracja Open-Meteo (bieżąca pogoda, prognoza, porównanie), obsługa błędów i kodów HTTP | Backend realizujący wszystkie funkcjonalności podstawowe | ⏳ Zaplanowany |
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

---

## Stos technologiczny

- **Backend:** FastAPI, Pydantic, Uvicorn
- **Baza danych i ORM:** SQLite, SQLAlchemy ORM
- **Klient HTTP / Zewnętrzne API:** `httpx` + **Open-Meteo** (Geocoding, Forecast, Archive — bez konieczności użycia klucza API)
- **Frontend:** HTML5, CSS3, Bootstrap 5, Vanilla JavaScript (`fetch()`), Chart.js
- **Data Science (Etap 5):** `pandas`, `numpy`, `scikit-learn` (analiza trendów, prognozowanie temperatury, klasyfikacja warunków pod aktywności)
- **Dokumentacja API:** automatyczny Swagger UI (`/docs`) i ReDoc (`/redoc`)

---

## Struktura projektu (stan po Etapie 1)

```text
AWP_projekt/
├── app/
│   ├── __init__.py
│   ├── main.py              # Punkt wejścia FastAPI i podstawowy endpoint "/"
│   ├── config.py            # Stałe konfiguracyjne i adresy Open-Meteo
│   ├── database.py          # Szkielet modułu bazy danych (implementacja w Etapie 2)
│   ├── models/              # Modele ORM SQLAlchemy (Etap 2+)
│   ├── schemas/             # Schematy Pydantic (Etap 2+)
│   ├── routers/             # Routery API (Etap 1: health.py)
│   ├── services/            # Integracja z Open-Meteo i logika biznesowa (Etap 2+)
│   └── analytics/           # Moduł Data Science (Etap 5)
├── frontend/
│   └── index.html           # Szkielet widoku webowego (rozbudowa w Etapie 4–5)
├── docs/
│   └── etap1_projekt_aplikacji.md
├── tests/                   # Testy automatyczne (Etap 2+)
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

## Uruchomienie szkieletu (Etap 1)

W PowerShell w katalogu głównym projektu:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Po uruchomieniu serwera dostępne będą:
- Główny adres API: `http://127.0.0.1:8000/`
- Status API (Etap 1): `http://127.0.0.1:8000/api/health`
- Dokumentacja Swagger UI: `http://127.0.0.1:8000/docs`
