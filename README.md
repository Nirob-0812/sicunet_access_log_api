
# Sicunet Access Log API (Django + DRF)

A small **Django 5 + Django REST Framework** API for recording door/card access events. Data is stored in **SQLite** (`db.sqlite3`).

The project exposes a single resource, `AccessLog`, with CRUD endpoints and simple query-parameter filtering.

## What’s in this repo

### Tech stack

- Django (project: `access_log_project`)
- Django REST Framework
- django-filter (for query-parameter filtering)
- SQLite (default Django DB)

### Data model

`AccessLog` (in `access_control.models`)

- `card_id` (string)
- `door_name` (string)
- `access_granted` (boolean)
- `timestamp` (auto-set on create)

The API serializes `timestamp` as a formatted string: `[YYYY-MM-DD HH:MM:SS]`.

## API

Base URL: `http://127.0.0.1:8000/`

- `GET /` redirects to `/api/logs/`
- `GET /api/logs/` list
- `POST /api/logs/` create
- `GET /api/logs/{id}/` detail
- `PUT /api/logs/{id}/` update (timestamp is read-only/ignored)
- `DELETE /api/logs/{id}/` delete (returns 204)

### Filtering

The list endpoint supports filtering via query parameters:

- `?id=123`
- `?card_id=C1001`
- `?door_name=Main%20Entrance`
- `?access_granted=true` (or `false`)

## System event log (signals + subprocess)

When an `AccessLog` is **created** or **deleted**, Django signals append a human-readable line to `system_events.log` in the project root (`settings.BASE_DIR`).

Implementation note: the write is performed through a child Python process via `subprocess.run(...)` (see `access_control/signals.py`).

Example lines:

```
[2026-01-07 10:35:15] - CREATE: Access log created for card C1001. Status: GRANTED.
[2026-01-07 10:38:00] - DELETE: Access log (ID: 15) for card C1001 was deleted.
```

## Run locally (Windows)

### 1) Create & activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2) Install dependencies

```powershell
pip install -r requirements.txt
```

### 3) Migrate DB

```powershell
python manage.py migrate
```

### 4) Start the server

```powershell
python manage.py runserver
```

Then open:

- `http://127.0.0.1:8000/api/logs/` (DRF browsable API)

> Note: Django Admin is not enabled in `INSTALLED_APPS` in this project, so `/admin/` is not configured by default.

## API examples

### Create a log

```bash
curl -X POST http://127.0.0.1:8000/api/logs/ \
  -H "Content-Type: application/json" \
  -d "{\"card_id\":\"C1001\",\"door_name\":\"Main Entrance\",\"access_granted\":true}"
```

### List logs

```bash
curl http://127.0.0.1:8000/api/logs/
```

### Filter logs

```bash
curl "http://127.0.0.1:8000/api/logs/?card_id=C1001"
curl "http://127.0.0.1:8000/api/logs/?access_granted=true"
curl "http://127.0.0.1:8000/api/logs/?id=1"
```

### Update (timestamp is ignored)

```bash
curl -X PUT http://127.0.0.1:8000/api/logs/1/ \
  -H "Content-Type: application/json" \
  -d "{\"card_id\":\"C1001\",\"door_name\":\"Main Entrance\",\"access_granted\":false,\"timestamp\":\"2000-01-01T00:00:00Z\"}"
```

### Delete

```bash
curl -X DELETE http://127.0.0.1:8000/api/logs/1/ -i
```

## Tests

```powershell
python manage.py test
```