# S7R-d [cdr-intel]

Call-detail-record analytics for telecom fraud and network analysis. Records are stored in
**PostgreSQL**, relationships are modelled as a **Neo4j** call graph, and a small **FastAPI**
service exposes contacts and risk scores.

Part of the **S7R-d [Built Different]** project line.

## What it does

- **Ingestion**: validates each CSV row (Pakistani mobile format, non-negative duration, caller
  differs from receiver), reports rejected lines, bulk-loads accepted rows.
- **Graph**: repeated calls between two SIMs collapse into one weighted `CALLED` edge
  (`count`, `total_duration`).
- **Analytics**: volume-based anomaly rule, z-score outliers, a bounded 0-100 risk score with
  low/medium/high bands, and DBSCAN clustering on standardised features.
- **API**: API-key protected, parameterised queries, input validation, paginated results.

## Quick start

```bash
cp .env.example .env            # then edit the passwords and API_KEY
docker compose --env-file .env up -d
pip install -e ".[dev]"
export $(grep -v '^#' .env | xargs)
cdr-intel ingest data/sample_cdr.csv
cdr-intel serve                  # http://127.0.0.1:8000/docs
```

```bash
curl -H "X-API-Key: $API_KEY" http://127.0.0.1:8000/contacts/03001111111
curl -H "X-API-Key: $API_KEY" "http://127.0.0.1:8000/risk/03001111111?calls_per_day=150&towers=4"
```

## CSV format

`caller,receiver,duration` are required. `started_at` (ISO 8601) and `tower_id` are optional.
See `data/sample_cdr.csv` (synthetic numbers).

## Development

```bash
pytest -q
ruff check src tests
```

CI runs both on Python 3.10 and 3.12.

## Responsible use

Call records are personal data. Use this project only with synthetic data, or with records you
are legally authorised to process (for example your own network's fraud-detection data, handled
under applicable law and your organisation's policy). Do not use it to monitor individuals
without that authority. Keep `.env` out of version control, and rotate any credential that has
ever been committed or shared.

## Layout

```
src/cdr_intel/   config, models, db, ingest, analytics, api, cli
sql/schema.sql   Postgres schema and indexes
tests/           unit and API tests (no database needed)
```
