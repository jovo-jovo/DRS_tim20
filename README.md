# Platforma za razmjenu ribolovnih lokacija i ulova

Projekat iz predmeta Distribuirani računarski sistemi (2026/2027), tim 20: Jovan, Danica, Tamara, Strahinja.

## Komponente

| Komponenta | Tehnologija |
| --- | --- |
| Client | React + Vite (JavaScript) |
| Engine | Flask (REST + Socket.IO) |
| Baza | PostgreSQL 16 (Docker) |
| Keš | Redis 7 (Docker) |
| Vremenska prognoza | Open-Meteo API |

## Potrebno na računaru

Git, Python 3.12, Node.js LTS i Docker Desktop.

## Prvo pokretanje

```bash
git clone https://github.com/jovo-jovo/DRS_tim20.git
cd DRS_tim20
cp .env.example .env              # Windows: copy .env.example .env
```

U `.env` upisati `JWT_SECRET_KEY` (generisati sa `python -c "import secrets; print(secrets.token_hex(32))"`) i Mailtrap podatke.

```bash
docker compose up -d db redis     # pokreće Postgres i Redis

cd engine
python -m venv venv
venv\Scripts\activate             # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
flask db upgrade                  # pravi tabele
python seed.py                    # test podaci
flask run --port 5000
```

U drugom terminalu:

```bash
cd client
cp .env.example .env              # Windows: copy .env.example .env
npm install
npm run dev                       # http://localhost:5173
```

Port 5173 je fiksan, jer engine (CORS) prima zahteve samo sa te adrese (`CLIENT_URL` u `.env`). Ako je zauzet, ugasiti program koji ga koristi.

Provera klijentskog koda pre commita: `npm run lint` i `npm run build`.

## Svaki sljedeći put

1. Pokrenuti Docker Desktop, pa `docker compose up -d db redis`.
2. U `engine/`: aktivirati venv i `flask run --port 5000`.
3. U `client/`: `npm run dev`.

Posle `git pull`: `pip install -r requirements.txt`, `npm install` i `flask db upgrade` ako se nešto promijenilo.

## Provjera Docker servisa

```bash
docker compose ps                 # db i redis treba da budu "healthy"
docker compose down               # gasi kontejnere (podaci baze ostaju u volumenu)
```

## Test nalozi

Popunjava se kad bude dodat `seed.py`.

## Česti problemi

- `port is already allocated` za 5432 ili 6379: ugasiti lokalni Postgres/Redis ili promijeniti `POSTGRES_PORT` / `REDIS_PORT` (i `DATABASE_URL` / `REDIS_URL`) u `.env`.
- Promjena `POSTGRES_PASSWORD` nema efekta na postojeću bazu: lozinka se postavlja samo pri prvom pokretanju. Rješenje: `docker compose down -v` (briše podatke baze), pa ponovo `up`.
- `venv\Scripts\activate` ne radi u PowerShellu: jednom pokrenuti `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
- `flask` nije prepoznat: venv nije aktiviran (na početku linije mora pisati `(venv)`).
