import copy
from concurrent.futures import Future
from unittest.mock import Mock, patch

import pytest
import requests

from app.services import weather
from app.services.circuit_breaker import CircuitBreaker
from app.services.fishing_score import score_days
from app.services.weather import WeatherError, fetch_forecast
from app.workers.pool import submit_task
from tests.test_circuit_breaker import FakeRedis

# Skraćen primer odgovora Open-Meteo (2 dana, po 2 satne vrednosti pritiska)
SAMPLE_RESPONSE = {
    "current": {
        "temperature_2m": 6.2,
        "wind_speed_10m": 12.0,
        "wind_direction_10m": 270,
        "pressure_msl": 1018.4,
    },
    "daily": {
        "time": ["2026-12-20", "2026-12-21"],
        "temperature_2m_max": [7.5, 9.0],
        "temperature_2m_min": [1.0, 2.0],
        "wind_speed_10m_max": [20.0, 8.0],
        "wind_direction_10m_dominant": [250, 180],
    },
    "hourly": {
        "time": ["2026-12-20T00:00", "2026-12-20T12:00", "2026-12-21T00:00", "2026-12-21T12:00"],
        "pressure_msl": [1016.0, 1018.0, 1020.0, None],
    },
}


def fake_response(json_data, status=200):
    """Lažni HTTP odgovor, umesto pravog poziva preko interneta."""
    response = Mock()
    response.json.return_value = json_data
    if status >= 400:
        response.raise_for_status.side_effect = requests.HTTPError(f"{status}")
    return response


@patch("app.services.weather.requests.get")
def test_parses_response(mock_get):
    mock_get.return_value = fake_response(SAMPLE_RESPONSE)

    result = fetch_forecast(45.25, 19.85)

    assert result["current"] == {
        "temperature_c": 6.2,
        "wind_speed_kmh": 12.0,
        "wind_direction_deg": 270,
        "pressure_hpa": 1018,
    }
    assert len(result["days"]) == 2
    assert result["days"][0] == {
        "date": "2026-12-20",
        "temp_min_c": 1.0,
        "temp_max_c": 7.5,
        "wind_speed_max_kmh": 20.0,
        "wind_direction_deg": 250,
        "pressure_hpa": 1017,  # prosek 1016 i 1018
    }
    # None se preskače u proseku
    assert result["days"][1]["pressure_hpa"] == 1020
    assert "fetched_at" in result


@patch("app.services.weather.requests.get")
def test_uses_timeout(mock_get):
    mock_get.return_value = fake_response(SAMPLE_RESPONSE)
    fetch_forecast(45.25, 19.85)
    assert mock_get.call_args.kwargs["timeout"] == 3


@patch("app.services.weather.requests.get")
def test_timeout_raises_weather_error(mock_get):
    mock_get.side_effect = requests.Timeout("predugo")
    with pytest.raises(WeatherError):
        fetch_forecast(45.25, 19.85)


@patch("app.services.weather.requests.get")
def test_server_error_raises_weather_error(mock_get):
    mock_get.return_value = fake_response({}, status=500)
    with pytest.raises(WeatherError):
        fetch_forecast(45.25, 19.85)


@patch("app.services.weather.requests.get")
def test_bad_data_raises_weather_error(mock_get):
    mock_get.return_value = fake_response({"nesto": "drugo"})
    with pytest.raises(WeatherError):
        fetch_forecast(45.25, 19.85)


# ---------- get_forecast: keš, circuit breaker, worker ----------

FORECAST = {
    "fetched_at": "2026-12-20T14:00:00+00:00",
    "current": {"temperature_c": 6.2, "wind_speed_kmh": 12.0, "wind_direction_deg": 270, "pressure_hpa": 1018},
    "days": [
        {"date": "2026-12-20", "temp_min_c": 10, "temp_max_c": 20, "wind_speed_max_kmh": 5,
         "wind_direction_deg": 250, "pressure_hpa": 1018},
    ],
}


def done_future(fn, *args):
    """Zamena za submit_task: odmah izračuna u istom procesu."""
    future = Future()
    future.set_result(fn(*args))
    return future


@pytest.fixture
def setup(monkeypatch):
    """Lažni keš, svež osigurač i lažni worker za svaki test."""
    cache = {}
    monkeypatch.setattr(weather, "cache_get", lambda key: cache.get(key))
    monkeypatch.setattr(weather, "cache_set", lambda key, value, ttl: cache.__setitem__(key, value))
    monkeypatch.setattr(weather, "submit_task", done_future)
    monkeypatch.setattr(weather, "breaker", CircuitBreaker(FakeRedis(), "cb:test", 3, 60))
    return cache


def copy_forecast(*args):
    # nova kopija svaki put, jer get_forecast dopisuje ocene u rečnik
    return copy.deepcopy(FORECAST)


def test_fresh_forecast_is_scored_and_cached(setup, monkeypatch):
    monkeypatch.setattr(weather, "fetch_forecast", copy_forecast)

    result = weather.get_forecast(45.2512, 19.8488)

    assert result["stale"] is False
    assert result["score"] == 100
    assert result["category"] == "povoljni"
    assert result["recommendation"]
    assert result["days"][0]["score"] == 100
    # oba ključa, sa koordinatama zaokruženim na 2 decimale
    assert "weather:45.25:19.85" in setup
    assert "weather_last:45.25:19.85" in setup


def test_cache_hit_does_not_call_api(setup, monkeypatch):
    setup["weather:45.25:19.85"] = {**FORECAST, "score": 50}
    api = Mock()
    monkeypatch.setattr(weather, "fetch_forecast", api)

    result = weather.get_forecast(45.25, 19.85)

    api.assert_not_called()
    assert result["score"] == 50
    assert result["stale"] is False


def test_api_down_returns_last_known_as_stale(setup, monkeypatch):
    setup["weather_last:45.25:19.85"] = {**FORECAST, "score": 60}
    monkeypatch.setattr(weather, "fetch_forecast", Mock(side_effect=WeatherError("ne radi")))

    result = weather.get_forecast(45.25, 19.85)

    assert result["stale"] is True
    assert result["score"] == 60


def test_api_down_and_nothing_saved_returns_none(setup, monkeypatch):
    monkeypatch.setattr(weather, "fetch_forecast", Mock(side_effect=WeatherError("ne radi")))
    assert weather.get_forecast(45.25, 19.85) is None


def test_open_breaker_skips_api(setup, monkeypatch):
    api = Mock(side_effect=WeatherError("ne radi"))
    monkeypatch.setattr(weather, "fetch_forecast", api)

    for _ in range(3):
        weather.get_forecast(45.25, 19.85)
    assert api.call_count == 3

    # osigurač je sad otvoren: API se više ne zove
    weather.get_forecast(45.25, 19.85)
    assert api.call_count == 3


def test_score_runs_in_real_worker_process():
    # pravi ProcessPoolExecutor: score_days mora moći da se pošalje drugom procesu
    result = submit_task(score_days, FORECAST["days"]).result(timeout=30)
    assert result[0]["score"] == 100
