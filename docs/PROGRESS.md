# DataGuard — progress and session handoff

Last updated: 2026-12-28
Current milestone: M1 — PostgreSQL vertical slice
Implementation state: implemented and verified using local PostgreSQL 16 binaries. Full Compose runtime verification is pending.

## Completed
- [x] Initial product concept and target users.
- [x] Qualitative competitor landscape and candidate differentiation.
- [x] Proposed product scope, technical architecture and roadmap.
- [x] Initial documentation and Codex instructions.
- [x] M0/M1 slice plan approved. Scoped decisions are recorded in ADR 016.
- [x] Compose development configuration, dependency lock, API health endpoints, and Alembic migration.
- [x] PostgreSQL connectivity and discovery, one partition row count check, and persistent manual run results on synthetic data.

## Pending
- [ ] Run clean Compose startup and the Compose test service on a Docker host.
- [ ] Review remaining proposed ADRs and define source management and application authentication for M2.
- [ ] Add ClickHouse/SQL Server, then remaining milestones per ROADMAP.md.

## Current assumptions
Self-hosted single-organization MVP; no external mandatory services; PostgreSQL internal metadata; no raw records retained by default; read-only sources. All proposed decisions can be revised with human agreement.

## Tests and verification
Validation used Python 3.12 and temporary PostgreSQL 16.2 binaries with separate internal and source databases. The source was seeded with `deploy/demo-source.sql`.

- `alembic upgrade head` applied the migration. `alembic check` reported no pending schema changes.
- `ruff check .` passed. `mypy dataguard` found no issues in six source files. `DATAGUARD_RUN_INTEGRATION=1 pytest -q` passed all seven tests.
- An HTTP smoke request created a failing run. After stopping the API and restarting PostgreSQL, a new API process retrieved the same saved result (82 rows, minimum 100).
- `docker-compose -f deploy/compose.yaml --profile test config --quiet` passed. Docker was unavailable, so the image build and container startup were not run.

## Risks
- Connector semantics differ, especially ClickHouse logical rows and SQL Server permissions.
- Broad scans and many concurrent checks can harm production workload.
- Cross-database counts can be misleading without aligned watermarks/partitions.
- Anomaly detection can generate false positives from seasonality, incomplete loads and short histories.
- Rule-engine breadth and UI complexity can delay a small-team MVP.

## Next session
Run the Docker acceptance check in the README. Use the PostgreSQL behavior verified by the integration tests as the starting point for the shared connector contract in M2.

## Session log template
| Date | Milestone | Changes / decisions | Tests and actual results | Blockers | Next action |
|---|---|---|---|---|---|
| 2026-12-18 | M0 | Starter documentation prepared; proposed scope recorded | Not applicable (no code) | Approval and open decisions | Plan M0/M1 |
| 2026-12-28 | M1 | Added the local PostgreSQL demo and persisted manual results | PostgreSQL integration and restart smoke passed; Compose configuration validated | Docker runtime unavailable | Run the demo on a Docker host |
