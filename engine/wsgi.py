# Ulazna tačka: `flask run` (razvoj) i `gunicorn wsgi:app` (Docker) traže ovaj fajl.
from app import create_app

app = create_app()
