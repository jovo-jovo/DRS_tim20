from app.api.auth import auth_bp
from app.api.forecast import forecast_bp
from app.api.health import health_bp
from app.api.locations import locations_bp
from app.api.uploads import uploads_bp


def register_blueprints(app):
    """Svaka oblast ima svoj blueprint; ovdje se svi registruju pod /api."""
    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(auth_bp, url_prefix="/api")
    app.register_blueprint(locations_bp, url_prefix="/api")
    app.register_blueprint(forecast_bp, url_prefix="/api")
    # Slike su van /api: URL je /uploads/<ime>
    app.register_blueprint(uploads_bp)
