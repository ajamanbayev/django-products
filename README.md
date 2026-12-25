# Trailhead Catalog

A Django product catalog for outdoor gear. Search by description, filter by category and tags, and combine those in one request.

## Requirements

- Docker with Compose, or
- Python 3.12 and PostgreSQL 14+

The catalog uses PostgreSQL full-text search and trigram indexes. SQLite is not supported.

## Run with Docker

From a clean checkout:

```bash
docker compose up --build
```

Open [http://localhost:8000](http://localhost:8000).

The first start migrates the database and loads the sample catalog.

Stop with `Ctrl+C`. Data stays in the `catalog_pg` volume.

## Run locally

Start PostgreSQL and create the database:

```bash
docker compose up -d db
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_catalog
python manage.py runserver
```

Default connection settings are database `catalog`, user `catalog`, password `catalog`, host `127.0.0.1`, port `5432`. Override them with `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, and `POSTGRES_PORT`.

## Try the features

Sample data is outdoor gear. Product names are short on purpose; the useful words live in the descriptions.

| What to try | URL |
| --- | --- |
| Search by description | [/?q=rainfly](http://localhost:8000/?q=rainfly) finds Ridgeline 2 |
| Partial word | [/?q=rainfl](http://localhost:8000/?q=rainfl) |
| Category | [/?category=kitchen](http://localhost:8000/?category=kitchen) |
| One tag | [/?tag=ultralight](http://localhost:8000/?tag=ultralight) |
| Several tags (AND) | [/?tag=waterproof&tag=ultralight](http://localhost:8000/?tag=waterproof&tag=ultralight) |
| Search and filters together | [/?q=tent&category=tents&tag=family](http://localhost:8000/?q=tent&category=tents&tag=family) |
| Same query as JSON | [/api/products/?q=rainfly&category=tents](http://localhost:8000/api/products/?q=rainfly&category=tents) |

The HTML form issues one GET request with `q`, `category`, and repeated `tag` values.

## Tests

PostgreSQL must be running.

```bash
docker compose up -d db
source .venv/bin/activate
python manage.py test
```

## Optional scale seed

The sample catalog is enough to try every feature. To insert generated rows for query checks:

```bash
python manage.py seed_catalog --bulk 10000
```

## Admin

```bash
python manage.py createsuperuser
```

Then open [http://localhost:8000/admin/](http://localhost:8000/admin/). Saving a product refreshes its stored search vector through a database trigger.

## AI use

This project was built with Cursor. The session transcript is in `ai-transcripts/`. See `ai-transcripts/README.md`.
