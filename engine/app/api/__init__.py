from app.api.health import health_bp


def register_blueprints(app):
    """Svaka oblast ima svoj blueprint; ovdje se svi registruju pod /api."""
    app.register_blueprint(health_bp, url_prefix="/api")
