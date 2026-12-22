import httpx
from fastapi import HTTPException
from app.schemas.weather import LocationSearchResult
from app.schemas.weather import CurrentWeatherResponse, LocationSearchResult,DailyForecastItem, ForecastResponse

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

async def _fetch_json(url: str, params: dict) -> dict:
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=503,
            detail="Przekroczono czas oczekiwania na odpowiedź z Open-Meteo.",
        )
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Błąd Open-Meteo: {exc}",
        )
async def search_locations(query: str, count: int = 5) -> list[LocationSearchResult]:
    data= await _fetch_json(
        GEOCODING_URL,
        params={
            "name":query,
            "count":count,
            "language":"pl",
            "format":"json"
        }
    )
    results=data.get("results",[])
    locations=[]
    for item in results:
        city=LocationSearchResult(
            name=item["name"],
            country=item.get("country") or "",
            admin1=item.get("admin1"),
            latitude=item["latitude"],
            longitude=item["longitude"],
            timezone=item.get("timezone") or "auto"
        )
        locations.append(city)
    return locations
async def get_current_weather(lat: float, lon: float) -> CurrentWeatherResponse:
    data= await _fetch_json(FORECAST_URL,
        params={
            "latitude":lat,
            "longitude":lon,
            "current": "temperature_2m,precipitation,wind_speed_10m,cloud_cover,weather_code",
            "timezone": "auto",
        }
    )
    current=data.get("current")
    if not current:
        raise HTTPException(status_code=502,detail="Open-Meteo nie zwróciła danych pogodowych")
    return CurrentWeatherResponse(
        latitude=lat,
        longitude=lon,
        recorded_at=current["time"],
        record_type="current",
        temperature_c=current["temperature_2m"],                         
        precipitation_mm=float(current.get("precipitation") or 0.0),
        wind_speed_kmh=float(current.get("wind_speed_10m") or 0.0),       
        cloud_cover_pct=int(round(current.get("cloud_cover") or 0)),  
        weather_code=current.get("weather_code"),
    )
async def get_weather_forecast(lat: float, lon: float, days: int = 7) -> ForecastResponse:
    data=await _fetch_json(FORECAST_URL,
            params={
                "latitude": lat,
            "longitude": lon,
            "daily": "temperature_2m_min,temperature_2m_max,precipitation_sum,wind_speed_10m_max,weather_code",
            "forecast_days":days,
            "timezone": "auto",
            }
                    )
    daily=data.get("daily")
    if not daily or not daily.get("time"):
        raise HTTPException(
            status_code=502,
            detail="Open-Meteo nie zwróciło prognozy wielodniowej.",
        )
    forecast_items=[]
    for i in range(len(daily["time"])):
        day=DailyForecastItem(
            date=daily["time"][i],
            temp_max_c=daily["temperature_2m_max"][i],
            temp_min_c=daily["temperature_2m_min"][i],
           precipitation_mm=float(daily["precipitation_sum"][i] or 0.0),
            wind_speed_kmh=float(daily["wind_speed_10m_max"][i] or 0.0),
            weather_code=daily["weather_code"][i]
        )
        forecast_items.append(day)
    return ForecastResponse(
        latitude=lat,
        longitude=lon,
        days=forecast_items
    )