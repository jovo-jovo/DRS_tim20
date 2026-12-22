from flask import Blueprint, jsonify

from app.extensions import db
from app.models.location import Location
from app.services.weather import get_forecast

forecast_bp = Blueprint("forecast", __name__)


def find_location(location_id):
    """Lokacija iz baze ili None (izdvojeno da bi se lako zamenilo u testovima)."""
    return db.session.get(Location, location_id)


@forecast_bp.get("/locations/<int:location_id>/forecast")
def location_forecast(location_id):
    """Prognoza i ocena povoljnosti za lokaciju (javno, bez prijave)."""
    location = find_location(location_id)
    if location is None:
        return jsonify({"error": "Lokacija nije pronađena"}), 404

    forecast = get_forecast(location.latitude, location.longitude)
    if forecast is None:
        # API ne radi i nemamo ni poslednji poznati podatak
        return jsonify({"error": "Prognoza trenutno nije dostupna"}), 503

    return jsonify({"location_id": location.id, **forecast}), 200
