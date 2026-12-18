# DataGuard — Product Requirements Document

Version 0.1 | 2026-12-18 | Proposed for review

## 1. Problem and outcome
Data engineers need evidence that data is reliable even when orchestration reports success. DataGuard should detect deviations from business expectations, provide reproducible evidence, and notify owners before downstream decisions are affected. It observes and validates; it does not transform or repair production data.

## 2. Audience and actors
| Actor | Needs |
|---|---|
| Administrator | Configure sources, credentials, permissions, schedules and resource budgets |
| Data engineer | Discover assets, configure checks, investigate failures, re-run monitoring |
| Data owner/viewer | Understand asset health, incidents and evidence without managing credentials |
| Pipeline/service account | Trigger checks and retrieve results via scoped API |

Initial deployment is one organization, self-hosted. Roles: admin, operator, viewer and scoped service account. Multi-tenant SaaS is out of scope.

## 3. MVP functional requirements (must unless noted)
| ID | Requirement | Acceptance criterion |
|---|---|---|
| DG-01 | Connection management | Admin can add/test/update/disable a PostgreSQL, ClickHouse or SQL Server connection; secret values never appear in list/detail/logs; failures are actionable. |
| DG-02 | Discovery | Browse visible databases/schemas/tables/columns and data types; select assets to monitor; refresh metadata; unauthorized assets are not shown. |
| DG-03 | Profiling | Capture timestamped row counts, null rates, distinct counts, numeric min/max/mean and freshness where supported; record exact/approximate method and filters. |
| DG-04 | Check configuration | Create/edit/disable/version checks through UI and API; validate parameter types, columns, thresholds and scope before scheduling. |
| DG-05 | Custom SQL | Run bounded, read-only scalar SQL checks using source permissions; invalid shape or SQL errors become execution errors. |
| DG-06 | Scheduling | Schedule recurring checks using timezone-aware schedules, run manually or trigger using API; record unique run identity, status, timestamps and retries. |
| DG-07 | Static evaluation | Evaluate inclusive thresholds/ranges, equality and boolean expectations; record observed value and expected condition. |
| DG-08 | Statistical monitoring | Compute rolling median/IQR or comparable simple baseline for selected numeric metrics; no alert if minimum history is absent; persist baseline and decision inputs. |
| DG-09 | Schema monitoring | Compare successive schema snapshots and detect added/removed columns and type/nullability changes where metadata permits. Distinguish initial snapshot from a change. |
| DG-10 | Reconciliation | Compare counts and numeric aggregates for explicitly aligned filters/partitions across supported databases; define absolute/relative tolerances; clearly distinguish same-row vs transformation-aware comparisons. |
| DG-11 | History and UI | Display source/asset health, check results, metric trends, schema changes, reconciliation and run history; distinguish stale/unknown data from passing checks. |
| DG-12 | Incidents | Open/deduplicate incident on failing result, update on repeat failure, support acknowledge, assign and resolve; passing follow-up can mark recovery with evidence. |
| DG-13 | Notifications | Deliver email/webhook notifications with severity, affected asset, metric, threshold and run reference; rate-limit/deduplicate and capture delivery outcome. |
| DG-14 | YAML/CLI | Validate/import/export versioned rule configuration; secrets must use references rather than plaintext; CLI can run a check and inspect results. |
| DG-15 | Access controls | Enforce role permissions server-side, including source edits and check runs; log security-sensitive changes. |
| DG-16 | Deployment | Bring up a fully local documented Docker Compose environment; migrate persistent storage; configure secrets and restart without losing history. |

## 4. Check catalog
MVP target: at least 20 useful templates (subject to connector capabilities). All checks have asset, scope, threshold or expectation, severity, optional schedule and owner.

| Category | Templates |
|---|---|
| Table | row count min/max/range, non-empty table, freshness/max age, expected partition present, partition row count |
| Completeness | null count, null percentage, non-null count |
| Uniqueness | duplicate count, duplicate percentage, unique column, composite-key uniqueness |
| Validity | numeric min/max/range, allowed values, string-length range, pattern match where supported |
| Consistency | cross-column comparison, conditional not-null, referential integrity |
| Custom | scalar numeric threshold or boolean SQL condition |
| Schema | expected column present, expected type, schema change detection |

A check may be exact, approximate or unsupported; expose capability and precision. Define duplicate percentage as excess duplicate rows divided by eligible row count (with null-key semantics explicit). Empty denominators yield skipped/not applicable unless rule explicitly defines otherwise. A zero observed value is valid, not missing.

## 5. Rule, time and result semantics
- Scope: entire table, bounded time window/partition, or configured predicate. Configure a freshness timestamp/partition expression; never assume physical modification time means business freshness.
- Support timestamp columns and integer business date/partition keys through validated formats and filters. Align source/target watermarks and logical snapshots; do not compare a still-loading partition by default.
- Rule changes create new versions; historical results retain the evaluated configuration.
- Execution outcome: queued/running/completed/error/cancelled. Check outcome: passed/failed/skipped/insufficient_history/error. Error means quality could not be established.
- Severity warning/error/critical is independent of outcome. Record observed and expected values, evaluation time, asset/scope, run ID and diagnostic error (redacted).
- Planned maintenance and pause/snooze suppress notification, not history.

## 6. Example workflows
1. Admin connects read-only warehouse, selects daily asset table and profiles current partition.
2. Engineer sets null percentage <= 0.1%, composite key uniqueness and update deadline. Rule runs daily; failure creates incident and webhook event.
3. Daily row count falls from ~1M to 420k. Statistical monitor reveals baseline and bounds (synthetic example). Operator acknowledges, fixes upstream process outside DataGuard, re-runs and verifies recovery.
4. SQL Server and ClickHouse comparable business-date partitions show unequal counts/amounts. DataGuard presents discrepancy, not an unsupported conclusion about missing rows.

## 7. Non-functional requirements
Read-only source permissions; encryption in transit and at rest for credentials; no raw records stored by default; secret redaction; network egress controls; query timeout, scan/row limits where available, worker concurrency per source; bounded retries; idempotency; backups and documented restore; no mandatory telemetry. Expose errors and capabilities rather than claiming universal support. Synthetic fixtures only.

## 8. Out of scope
ETL/ELT, transformation, orchestration replacement, BI reporting, full metadata governance, database tuning, automated production repair, full infrastructure monitoring. Advanced row-level diff, Airflow/Kafka integration, data contracts, automated lineage, BI impact and AI are later phases.

## 9. Proposed success targets
Install <10 minutes and initial connection <5 minutes on documented environment; 3 connectors; >=20 checks; benchmark 500 monitored tables under defined hardware/data/cadence and source load budgets; alert within 5 minutes after completed failing check; zero mandatory cloud dependencies and raw-data export by default. Not yet measured or guaranteed. Validate false-positive rates and alert usefulness with pilot users.

## 10. Open questions
License/open-core split; target OS/architecture; authentication method for initial deploy; secret key rotation; daily scheduling conventions; exact benchmark hardware/data size; default retention; supported SQL dialect versions; expected incident recovery policy. Resolve before relevant implementation.
