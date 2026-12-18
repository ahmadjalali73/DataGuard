# DataGuard — roadmap

Planning baseline: 2026-12-18. Milestone sequence is more important than estimated dates. Original discussion proposed ~12 weeks for a small experienced team; this is not a validated delivery commitment, especially for part-time solo work. Do not start a later milestone until foundational tests pass.

| Milestone | Indicative period | Deliverable / exit condition |
|---|---|---|
| M0 — Design | Week 1 | Review PRD, decide authentication/configuration, define connector and check interfaces, repository layout, test strategy and risk register. Human approves plan. |
| M1 — Vertical slice | Weeks 1–3 | Compose dev environment; API health; migrations; synthetic PostgreSQL connection discovery; one bounded row-count/non-null check; manual trigger stores result. Unit and integration tests. |
| M2 — Data discovery and connectors | Weeks 3–5 | Add ClickHouse and SQL Server adapters with capability matrix; source CRUD/auth; dataset inventory; profiling; connector contract tests. |
| M3 — Quality rules and scheduling | Weeks 4–7 | Versioned checks; UI/API configuration; YAML/CLI basics; >=20 useful templates (subject to support); timezone-aware scheduling, timeouts, retries, deduplication tested. |
| M4 — Observability and reconciliation | Weeks 6–9 | Schema snapshots/diff; simple statistical baseline; count/aggregate cross-engine comparisons, aligned filters and tolerances; synthetic anomaly and mismatch scenarios. |
| M5 — Incident UX and alerting | Weeks 7–10 | UI history, asset health, metric trends, reconciliation, incident acknowledge/recovery, email/webhook delivery and deduplication; access controls tested. |
| M6 — Release hardening | Weeks 10–12 | Clean install, backups/restore, secrets redaction, load and failure tests, docs, sample datasets, reproducible pilot deployment. Release only if critical issues resolved. |

## M0 — First Codex task
- Inspect starter docs and local repo; summarize approved and unresolved assumptions.
- Propose minimal project layout, code conventions, dependency choices and compatible database versions.
- Draft API/check/connector contracts, persistence entities and security approach.
- Identify risks and a vertical slice plan, including how it will be tested.
- Wait for human approval before application code.

## MVP acceptance scenario
Against three synthetic source engines, configure a daily monitored asset, discover columns, profile a bounded partition, run quality checks, detect a deliberate schema change and row-count anomaly (after sufficient history), compare aggregate data across two engines, notify one deduplicated incident, acknowledge it, re-run after repair outside DataGuard and verify recovery. Restart internal services without losing configuration or history. Test execution errors, unsupported capabilities, empty-table behavior and scoped permissions separately.

## V2 — Extend reliability
- Partition checksums, bounded key/column-level reconciliation, richer data contracts.
- Airflow DAG events and Kafka consumer lag integration; correlate only with evidence.
- Seasonal baselines, business-day calendars, maintenance suppressions and richer diagnostics.
- Manually declared dataset dependencies, incident assignment and investigation workflows.

## V3 — Broader ecosystem
- Automated table/column lineage via SQL parsing and OpenLineage where feasible.
- Superset/Metabase and other BI impact integrations.
- Optional AI assistant for sanitized incident explanation and read-only diagnostic suggestions; no autonomous repair.
- Additional database and object-store connectors, scale improvements and potential enterprise deployment options.

## Release gate
Each milestone requires passing relevant tests, documented limitations and reproducible setup instructions. Record actual progress in PROGRESS.md; date changes are not commitments. Prioritize a small pilot over maximal connector/feature breadth. Reassess MVP scope when implementation estimates reveal risk.
