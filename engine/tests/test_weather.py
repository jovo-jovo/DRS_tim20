from unittest.mock import Mock, patch

import pytest
import requests

from app.services.weather import WeatherError, fetch_forecast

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
