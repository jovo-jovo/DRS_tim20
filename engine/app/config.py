import os
from datetime import timedelta

from dotenv import load_dotenv

# Učitava .env iz korijena repoa (traži ga i u folderima iznad).
# Promjenljive koje već postoje (npr. iz Dockera) se ne pregaze.
load_dotenv()

# Folder engine/ (relativne putanje iz .env se računaju od njega)
ENGINE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def required_env(name):
    """Vraća vrijednost iz okruženja ili prekida start sa jasnom porukom."""
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Nedostaje {name} u .env fajlu")
    return value


class Config:
    SQLALCHEMY_DATABASE_URI = required_env("DATABASE_URL")
    REDIS_URL = required_env("REDIS_URL")

    JWT_SECRET_KEY = required_env("JWT_SECRET_KEY")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        minutes=int(os.getenv("JWT_ACCESS_TOKEN_MINUTES", "60"))
    )

    # Jedina adresa kojoj CORS dozvoljava pristup (REST i Socket.IO)
    CLIENT_URL = os.getenv("CLIENT_URL", "http://localhost:5173")

    # Slike: apsolutna putanja do foldera i najveća veličina zahtjeva (veći daje 413)
    UPLOAD_FOLDER = os.path.join(ENGINE_DIR, os.getenv("UPLOAD_FOLDER", "uploads"))
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB

    # Broj procesa u zajedničkom ProcessPoolExecutor-u
    WORKER_PROCESSES = int(os.getenv("WORKER_PROCESSES", "2"))

    # Circuit breaker za Open-Meteo: posle toliko uzastopnih grešaka API se
    # ne zove CB_OPEN_SECONDS sekundi
    CB_FAILURE_THRESHOLD = int(os.getenv("CB_FAILURE_THRESHOLD", "3"))
    CB_OPEN_SECONDS = int(os.getenv("CB_OPEN_SECONDS", "60"))
