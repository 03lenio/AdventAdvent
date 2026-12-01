# Adventskalender

24 Türchen, Inhalte per Admin-Panel, gespeichert in SQLite.
Welche Türchen schon geöffnet wurden, merkt sich der Browser (localStorage).

- **Backend:** Flask (JSON-API unter `/api`), SQLite – [backend/](backend/)
- **Frontend:** Svelte 5 + Vite + Tailwind CSS 4 – [frontend/](frontend/)

Im Betrieb laufen zwei Container: **nginx** liefert das gebaute Frontend aus und leitet
`/api` sowie `/health` an das **Flask-Backend** weiter
([frontend/nginx.conf](frontend/nginx.conf)). Das Backend ist nur im internen
Docker-Netz erreichbar.

### Aufbau des Backends

```
backend/
├── app.py          Einstiegspunkt (gunicorn backend.app:app)
├── __init__.py     create_app() – App-Factory
├── config.py       Konfiguration aus Umgebungsvariablen
├── advent.py       Kalender-Logik (welches Türchen ist offen?)
├── db/
│   ├── connection.py   Verbindung pro Request, Schema, init_db
│   └── rewards.py      Abfragen auf der Tabelle rewards
└── routes/
    ├── public.py   /api/calendar, /api/door/<tag>, /health
    ├── auth.py     /api/session, /api/login, /api/logout
    ├── admin.py    /api/admin/* (nur eingeloggt)
    └── utils.py    gemeinsame Helfer + Kalender-/Türchen-Antworten
```

## Starten (Docker)

```bash
docker compose up -d --build
```

- Kalender: http://localhost:8000
- Admin: http://localhost:8000/admin (Standard: `admin` / `advent2026`)
- Testmodus: http://localhost:8000/admin/test – derselbe Kalender, aber jedes Türchen
  ist klickbar. Nur für eingeloggte Admins, nichts wird im Browser gespeichert.

Die Datenbank liegt im Volume `advent-data` und übersteht Neustarts und Rebuilds.

## Einstellungen

Per Umgebungsvariable oder `.env`-Datei neben `docker-compose.yml`:

| Variable                | Standard        | Zweck                                         |
|-------------------------|-----------------|-----------------------------------------------|
| `ADVENT_ADMIN_USER`     | `admin`         | Admin-Benutzername                            |
| `ADVENT_ADMIN_PASSWORD` | `advent2026`    | Admin-Passwort, **bitte ändern**              |
| `ADVENT_UNLOCK_ALL`     | `0`             | `1` = alle Türchen offen (zum Testen)         |
| `ADVENT_TZ`             | `Europe/Berlin` | Zeitzone, ab wann ein Türchen aufgeht         |
| `ADVENT_YEAR`           | aktuelles Jahr  | Jahr des Kalenders                            |
| `ADVENT_SECRET_KEY`     | Datei neben DB  | Session-Secret (sonst `data/.secret_key`)     |
| `ADVENT_DB`             | `data/advent.db`| Pfad zur SQLite-Datei                         |
| `ADVENT_PORT`           | `8000`          | Port auf dem Host (nur an 127.0.0.1 gebunden) |

Alle Werte werden zentral in [backend/config.py](backend/config.py) gelesen.

## Deployment

Auf dem Server läuft dasselbe `docker compose`, davor Caddy als Reverse-Proxy mit
automatischem HTTPS. Deployt wird per Ansible aus WSL: Änderungen pushen, dann

```bash
deploy linas-advent
```

Der Server holt sich den neuen Stand von GitHub und baut die Container neu.
Das echte Admin-Passwort steht nur auf dem Server (`.env`), nicht im Repo.

## Entwickeln ohne Docker

Zwei Terminals:

```bash
# 1) Backend auf :5000
pip install -r requirements.txt
python -m backend.app

# 2) Frontend mit Hot Reload auf :5173 (leitet /api an :5000 weiter)
cd frontend
npm install
npm run dev
```

Dann http://localhost:5173 öffnen. Die DB liegt lokal unter `data/advent.db`.

## API

| Methode | Pfad                  | Zweck                                    |
|---------|-----------------------|------------------------------------------|
| GET     | `/api/calendar`       | Jahr + Türchen (Reihenfolge, offen/zu)   |
| GET     | `/api/door/<tag>`     | Inhalt eines Türchens (403, wenn zu)     |
| GET     | `/api/bonus/<key>`    | Bonus im Hintergrund: `cabin` (Hüttentür), `gifts` (Geschenke), `santa` (Weihnachtsmann); ein neuer pro Tag (sonst 403 `daily_limit`), geöffnete bleiben offen, Admins ausgenommen |
| GET     | `/api/session`        | Ist man als Admin eingeloggt?            |
| POST    | `/api/login`          | `{username, password}` als JSON          |
| POST    | `/api/logout`         | Ausloggen                                |
| GET/PUT | `/api/admin/rewards`  | Alle Inhalte lesen / speichern (Admin), `{rewards, bonuses}` |
| GET     | `/api/admin/calendar` | Kalender mit allen Türchen offen (Admin) |
| GET     | `/api/admin/door/<tag>` | Inhalt unabhängig vom Datum (Admin)    |
