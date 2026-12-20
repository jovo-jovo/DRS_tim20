# Ekstenzije se prave ovdje bez aplikacije, a vezuju se za nju u create_app().
# Tako ih ostali moduli mogu uvesti bez kružnih importa.
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from flask_socketio import SocketIO
from flask_sqlalchemy import SQLAlchemy
from redis import Redis
from sqlalchemy import MetaData

from app.config import Config

# Pravilo imenovanja ograničenja (ključevi, unique, check). Kad svako ograničenje
# ima predvidivo ime, kasnije migracije mogu da ga izmijene ili obrišu.
naming_convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

db = SQLAlchemy(metadata=MetaData(naming_convention=naming_convention))
migrate = Migrate()
jwt = JWTManager()
cors = CORS()
socketio = SocketIO()

# Redis klijent se ne konektuje odmah, nego pri prvoj komandi.
# decode_responses=True: vrijednosti se vraćaju kao str, a ne bytes.
redis_client = Redis.from_url(Config.REDIS_URL, decode_responses=True)
