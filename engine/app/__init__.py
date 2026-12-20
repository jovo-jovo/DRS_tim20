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
    from app.sockets.events import register_socket_events
    from app.utils.errors import register_error_handlers
    from app.utils.jwt_callbacks import register_jwt_callbacks

    register_jwt_callbacks(jwt)
    register_error_handlers(app)
    register_blueprints(app)
    register_socket_events(socketio)

    return app
