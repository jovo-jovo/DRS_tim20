import os
from datetime import timedelta

from dotenv import load_dotenv

# Učitava .env iz korijena repoa (traži ga i u folderima iznad).
# Promjenljive koje već postoje (npr. iz Dockera) se ne pregaze.
load_dotenv()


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
