# Ekstenzije se prave ovdje bez aplikacije, a vezuju se za nju u create_app().
# Tako ih ostali moduli mogu uvesti bez kružnih importa.
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from flask_socketio import SocketIO
from flask_sqlalchemy import SQLAlchemy
from redis import Redis

from app.config import Config

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
cors = CORS()
socketio = SocketIO()

# Redis klijent se ne konektuje odmah, nego pri prvoj komandi.
# decode_responses=True: vrijednosti se vraćaju kao str, a ne bytes.
redis_client = Redis.from_url(Config.REDIS_URL, decode_responses=True)
