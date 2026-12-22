from types import SimpleNamespace

import pytest

from app import create_app
from app.api import forecast

FORECAST = {
    "stale": False,
    "fetched_at": "2026-12-20T14:00:00+00:00",
    "current": {"temperature_c": 6.2, "wind_speed_kmh": 12.0, "wind_direction_deg": 270, "pressure_hpa": 1018},
    "score": 72,
    "category": "povoljni",
    "recommendation": "Dobri uslovi za pecanje, vredi krenuti.",
    "days": [],
}

# Lažna lokacija umesto reda iz baze
LOCATION = SimpleNamespace(id=5, latitude=45.25, longitude=19.85)


@pytest.fixture
def client():
    return create_app().test_client()


def test_returns_forecast(client, monkeypatch):
    monkeypatch.setattr(forecast, "find_location", lambda location_id: LOCATION)
    monkeypatch.setattr(forecast, "get_forecast", lambda lat, lon: FORECAST)

    response = client.get("/api/locations/5/forecast")

    assert response.status_code == 200
    data = response.get_json()
    assert data["location_id"] == 5
    assert data["score"] == 72
    assert data["stale"] is False


def test_unknown_location_returns_404(client, monkeypatch):
    monkeypatch.setattr(forecast, "find_location", lambda location_id: None)

    response = client.get("/api/locations/999/forecast")

    assert response.status_code == 404
    assert response.get_json() == {"error": "Lokacija nije pronađena"}


def test_no_forecast_returns_503(client, monkeypatch):
    monkeypatch.setattr(forecast, "find_location", lambda location_id: LOCATION)
    monkeypatch.setattr(forecast, "get_forecast", lambda lat, lon: None)

    response = client.get("/api/locations/5/forecast")

    assert response.status_code == 503
    assert response.get_json() == {"error": "Prognoza trenutno nije dostupna"}
