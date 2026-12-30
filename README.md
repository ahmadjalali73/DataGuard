# DataGuard

**Working title:** DataGuard — verify your data before it reaches your business.

DataGuard is a proposed self-hosted data reliability and observability platform. It monitors datasets, evaluates explicit quality rules, detects unexpected changes, compares data across sources and helps data engineers investigate incidents.

## Why
A successful ETL job does not guarantee complete, correct or timely data. A pipeline may finish successfully while a destination is missing rows, an important column changes type or daily aggregates drift.

## Target users
Data engineers and data platform operators at small and midsize organizations, especially those with on-premises or hybrid infrastructure, heterogeneous SQL sources and Airflow/custom Python workflows. The initial customer and commercial positioning are hypotheses, not validated market findings.

## Core pillars
- **Data quality:** Are datasets meeting explicit expectations?
- **Anomaly detection:** Are observed metrics consistent with expected behavior?
- **Reconciliation:** Does the destination match the trusted source or expected transformation?

Supporting capabilities: metadata discovery, profiling, schema monitoring, scheduling, incident management and alerting. Future integrations provide pipeline event correlation and lineage.

## Status
M1 implements a local API and one manual PostgreSQL check with saved results. See the [progress log](docs/PROGRESS.md) for verification and environment limits.

## Proposed stack
FastAPI, Python, React/TypeScript, PostgreSQL, Celery, Redis, Docker Compose. Initial monitored databases: PostgreSQL, ClickHouse and SQL Server. Native adapters isolate dialect differences. No required cloud services.

## Run the M1 demo

From the repository root with Docker and Docker Compose available:

```bash
docker compose -f deploy/compose.yaml up --build -d
curl -fsS http://127.0.0.1:8000/health/ready
```

The API applies the Alembic migration on startup. If the first readiness request arrives during startup, retry it once the API is listening. The Compose credentials are for this local synthetic demo. You can try the requests below in the browser at [Interactive API docs](http://127.0.0.1:8000/docs).

```bash
curl -fsS -X POST http://127.0.0.1:8000/api/v1/sources/demo/test
curl -fsS http://127.0.0.1:8000/api/v1/sources/demo/datasets
curl -fsS -X POST http://127.0.0.1:8000/api/v1/checks/minimum-daily-orders/runs \
  -H 'Content-Type: application/json' -d '{"partition_date":"2026-01-01"}'
```

Copy the returned `run_id` into the result request:

```bash
curl -fsS http://127.0.0.1:8000/api/v1/runs/RUN_ID
```

For January 1 the result is `passed` with 120 rows. Repeat the trigger for January 2 to see `failed` with 82 rows. The minimum is 100 on both dates. If the source is unreachable, the saved result has outcome `error` and no observed count.

To check persistence, stop the demo with `docker compose -f deploy/compose.yaml down`, start it again with the startup command above, and fetch the same run ID when the API is ready. The named volumes preserve the fixture and run history.

Run lint, types, unit tests, and PostgreSQL integration tests together:

```bash
docker compose -f deploy/compose.yaml --profile test run --build --rm test
```

## Read the code in request order

1. [API routes](backend/dataguard/api.py) receive the dataset request or run date.
2. [PostgreSQL adapter](backend/dataguard/postgres.py) lists readable relations and counts rows for the selected date.
3. [Check service](backend/dataguard/service.py) turns the measurement into a result using the threshold in the [domain model](backend/dataguard/domain.py).
4. [Run storage](backend/dataguard/persistence.py) writes and reads the result table created by the [migration](backend/migrations/versions/0001_check_runs.py).

## Documentation
- [Product requirements](docs/PRD.md)
- [Technical architecture](docs/ARCHITECTURE.md)
- [Roadmap](docs/ROADMAP.md)
- [Competitor analysis](docs/COMPETITORS.md)
- [Architecture decisions](docs/DECISIONS.md)
- [Progress and handoff](docs/PROGRESS.md)

## License and name
Undecided. The name is a working title; check availability before publication. Review third-party licenses before reuse. No competitor code has been incorporated.
