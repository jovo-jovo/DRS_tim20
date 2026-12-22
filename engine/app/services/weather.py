from datetime import datetime, timezone

import requests

# Open-Meteo: besplatan vremenski API, ne traži ključ.
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT_SECONDS = 3
FORECAST_DAYS = 5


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
