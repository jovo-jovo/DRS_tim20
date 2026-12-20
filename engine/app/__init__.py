from flask import Flask

from app.config import Config
from app.extensions import cors, db, jwt, migrate, socketio


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    client_url = app.config["CLIENT_URL"]

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": client_url}})
    # threading mod: radi bez eventlet/gevent, WebSocket preko simple-websocket
    socketio.init_app(app, async_mode="threading", cors_allowed_origins=client_url)

    # Uvoz modela registruje tabele, da ih Flask-Migrate vidi.
    from app import models  # noqa: F401
    from app.api import register_blueprints

    register_blueprints(app)

    return app
