import logging
from datetime import datetime, timezone

import requests

from app.config import Config
from app.extensions import redis_client
from app.services.cache import cache_get, cache_set
from app.services.circuit_breaker import CircuitBreaker
from app.services.fishing_score import score_days
from app.workers.pool import submit_task

logger = logging.getLogger(__name__)

# Open-Meteo: besplatan vremenski API, ne traži ključ.
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT_SECONDS = 3
FORECAST_DAYS = 5

# Redis TTL-ovi (docs-local/API.md)
CACHE_TTL_SECONDS = 30 * 60           # weather:<lat>:<lon>
LAST_KNOWN_TTL_SECONDS = 7 * 24 * 3600  # weather_last:<lat>:<lon>

# Koliko čekamo da worker proces izračuna ocenu
WORKER_TIMEOUT_SECONDS = 5

# Jedan osigurač za Open-Meteo, stanje je u Redisu pod cb:open-meteo
breaker = CircuitBreaker(
    redis_client, "cb:open-meteo", Config.CB_FAILURE_THRESHOLD, Config.CB_OPEN_SECONDS
)


def get_forecast(lat, lon):
    """Prognoza sa ocenom za datu tačku.

    Redosled: keš -> Open-Meteo (kroz circuit breaker) -> poslednji poznati podatak.
    Vraća rečnik sa "stale": False/True, ili None ako prognoze nema nigde.
    """
    # Zaokruživanje na 2 decimale (~1 km), da obližnje lokacije dele keš
    point = f"{round(lat, 2):.2f}:{round(lon, 2):.2f}"
    cache_key = f"weather:{point}"
    last_key = f"weather_last:{point}"

    cached = cache_get(cache_key)
    if cached is not None:
        return {**cached, "stale": False}

    if breaker.allow_request():
        try:
            forecast = fetch_forecast(lat, lon)
        except WeatherError as error:
            logger.warning("%s", error)
            breaker.record_failure()
        else:
            breaker.record_success()
            add_scores(forecast)
            cache_set(cache_key, forecast, CACHE_TTL_SECONDS)
            cache_set(last_key, forecast, LAST_KNOWN_TTL_SECONDS)
            return {**forecast, "stale": False}

    # API ne radi (ili je osigurač otvoren): poslednji poznati podatak
    last = cache_get(last_key)
    if last is not None:
        return {**last, "stale": True}
    return None


def add_scores(forecast):
    """Dodaje ocenu svakom danu i ukupnu ocenu (za danas, prvi dan)."""
    try:
        # Računanje ide u zaseban proces (zajednički ProcessPoolExecutor)
        scores = submit_task(score_days, forecast["days"]).result(timeout=WORKER_TIMEOUT_SECONDS)
    except Exception as error:
        # Ako worker ne odgovori, računamo ovde, da korisnik ipak dobije ocenu
        logger.error("Worker nije izračunao ocenu, računam u glavnom procesu: %r", error)
        scores = score_days(forecast["days"])

    for day, result in zip(forecast["days"], scores):
        day["score"] = result["score"]
        day["category"] = result["category"]

    today = scores[0] if scores else {"score": None, "category": None, "recommendation": None}
    forecast["score"] = today["score"]
    forecast["category"] = today["category"]
    forecast["recommendation"] = today["recommendation"]


class WeatherError(Exception):
    """Open-Meteo nije odgovorio ili je vratio neispravne podatke."""


def fetch_forecast(lat, lon):
    """Preuzima trenutno vreme i prognozu za FORECAST_DAYS dana.

    Vraća rečnik u obliku iz docs-local/API.md (bez ocene, nju dodaje get_forecast):
    {"fetched_at": ..., "current": {...}, "days": [...]}
    Ako nešto ne valja, baca WeatherError.
    """
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,wind_speed_10m,wind_direction_10m,pressure_msl",
        "daily": "temperature_2m_max,temperature_2m_min,wind_speed_10m_max,wind_direction_10m_dominant",
        # Dnevni pritisak Open-Meteo ne daje, pa ga računamo kao prosek satnih vrednosti
        "hourly": "pressure_msl",
        "forecast_days": FORECAST_DAYS,
        "timezone": "auto",
    }
    try:
        response = requests.get(OPEN_METEO_URL, params=params, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()  # 4xx i 5xx postaju greška
        return parse_response(response.json())
    except (requests.RequestException, ValueError, KeyError, TypeError) as error:
        raise WeatherError(f"Open-Meteo nije dostupan: {error}") from error


def parse_response(data):
    """Pretvara odgovor Open-Meteo u naš oblik."""
    current = data["current"]
    daily = data["daily"]
    daily_pressure = average_pressure_by_date(data["hourly"])

    days = []
    for i, date in enumerate(daily["time"]):
        days.append({
            "date": date,
            "temp_min_c": daily["temperature_2m_min"][i],
            "temp_max_c": daily["temperature_2m_max"][i],
            "wind_speed_max_kmh": daily["wind_speed_10m_max"][i],
            "wind_direction_deg": daily["wind_direction_10m_dominant"][i],
            "pressure_hpa": daily_pressure.get(date),
        })

    return {
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "current": {
            "temperature_c": current["temperature_2m"],
            "wind_speed_kmh": current["wind_speed_10m"],
            "wind_direction_deg": current["wind_direction_10m"],
            "pressure_hpa": round_or_none(current["pressure_msl"]),
        },
        "days": days,
    }


def average_pressure_by_date(hourly):
    """Od satnih vrednosti pritiska pravi {"2026-12-20": 1017, ...}."""
    values_by_date = {}
    for time, pressure in zip(hourly["time"], hourly["pressure_msl"]):
        if pressure is None:
            continue
        date = time[:10]  # "2026-12-20T13:00" -> "2026-12-20"
        values_by_date.setdefault(date, []).append(pressure)
    return {date: round(sum(values) / len(values)) for date, values in values_by_date.items()}


def round_or_none(value):
    return round(value) if value is not None else None
