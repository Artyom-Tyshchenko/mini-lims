# Mini-LIMS

A small REST API for tracking laboratory samples, the analyses run on them, and their results.
It is a simplified version of a LIMS (Laboratory Information Management System), the kind of
software I used as a user during my 4+ years as an analytical chemist in pharma/biotech.

**Stack:** Python 3.12 · FastAPI · SQLAlchemy 2 · PostgreSQL · Pydantic · pytest · Docker Compose

## Features

- CRUD for samples (unique sample code, filtering by status, pagination)
- Add analyses to a sample (method, analyte, unit) and record results
- Automatic sample status workflow (see below)
- Input validation, clear error codes (404 / 409 / 422)
- Interactive API docs (Swagger UI) out of the box
- Automated tests (13 tests, no PostgreSQL needed to run them)

## Quick start (Docker)

```bash
git clone https://github.com/Artyom-Tyshchenko/mini-lims
cd mini-lims
docker compose up --build
```

Open http://localhost:8000/docs and try the API in the browser.

## Run locally (without Docker)

You need Python 3.12+ and a running PostgreSQL.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

export DATABASE_URL=postgresql+psycopg2://lims:lims@localhost:5432/lims
uvicorn app.main:app --reload
```

## Run the tests

```bash
pip install -r requirements-dev.txt
pytest
```

Tests use a temporary SQLite file, so they run without PostgreSQL.

## API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/samples` | Register a sample |
| GET | `/samples?status=&limit=&offset=` | List samples (filter + pagination) |
| GET | `/samples/{id}` | Get one sample |
| PATCH | `/samples/{id}` | Update a sample (only sent fields change) |
| DELETE | `/samples/{id}` | Delete a sample and its analyses |
| POST | `/samples/{id}/analyses` | Add an analysis to a sample |
| GET | `/samples/{id}/analyses` | List analyses of a sample |
| PUT | `/analyses/{id}/result` | Set the result of an analysis |

### Example

```bash
# 1. Register a sample
curl -X POST localhost:8000/samples -H "Content-Type: application/json" \
  -d '{"code": "S-2026-001", "name": "Tap water, building 2", "material": "water"}'

# 2. Plan an analysis
curl -X POST localhost:8000/samples/1/analyses -H "Content-Type: application/json" \
  -d '{"method": "HPLC", "analyte": "Caffeine", "unit": "mg/L"}'

# 3. Record the result
curl -X PUT localhost:8000/analyses/1/result -H "Content-Type: application/json" \
  -d '{"result_value": 12.5}'
```

## Sample status workflow

```
received --(analysis added)--> in_progress --(all analyses completed)--> done
                                    ^                                      |
                                    +-------(new analysis added)----------+
```

A sample can also be set to `rejected` manually (e.g. bad quality). Analyses cannot be added
to a rejected sample. A result can be set only once per analysis.

## Project structure

```
app/
  main.py          # app creation, startup, router registration
  database.py      # engine, session, get_db dependency
  models.py        # SQLAlchemy tables: Sample, Analysis
  schemas.py       # Pydantic request/response models
  routers/
    samples.py     # sample endpoints
    analyses.py    # analysis endpoints + status rules
tests/             # pytest tests
Dockerfile
docker-compose.yml # API + PostgreSQL with healthcheck
```

## Possible next steps

- Database migrations with Alembic (tables are currently created on startup)
- Authentication (JWT) and user roles (analyst / manager)
- Logging and CI (GitHub Actions running pytest)
- Async SQLAlchemy
