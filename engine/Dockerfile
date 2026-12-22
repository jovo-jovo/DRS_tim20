# Engine (Flask) u produkcionom režimu, preko gunicorn-a.
FROM python:3.14-slim

# Python ne pravi .pyc fajlove i odmah ispisuje logove (bez baferovanja)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Prvo samo zavisnosti: Docker ih kešira, pa se ponovo instaliraju
# samo kad se promeni requirements.txt, a ne pri svakoj izmeni koda
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

# Pri pokretanju: primeni migracije baze, pa digni server.
# Jedan gunicorn worker sa više niti: Socket.IO (async_mode="threading")
# zahteva da svi klijenti budu na istom procesu.
CMD ["sh", "-c", "flask --app wsgi db upgrade && gunicorn --bind 0.0.0.0:5000 --workers 1 --threads 50 wsgi:app"]
