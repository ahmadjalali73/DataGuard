# DataGuard — Technical architecture
Version 0.1 | Proposed design

## 1. System overview
```mermaid
flowchart TD
  UI[React UI] --> API[FastAPI REST API]
  CLI[CLI / external trigger] --> API
  API --> PG[(Internal PostgreSQL)]
  API --> Q[Redis task broker]
  S[Single scheduler] --> PG
  S --> Q
  Q --> W[Celery execution workers]
  W --> E[Checks / profiling / reconciliation / anomaly evaluation]
  E --> A[Connector adapters]
  A --> P[(Source PostgreSQL)]
  A --> C[(Source ClickHouse)]
  A --> M[(Source SQL Server)]
  W --> PG
  PG --> N[Notification worker]
  N --> H[Email / webhook]
```
Source databases are external systems with read-only credentials. Internal PostgreSQL is distinct. Results and state are authoritative in PostgreSQL, not the broker. Initially run a single scheduler instance; use a distributed lock or lease before supporting multiple schedulers.

## 2. Components and responsibilities
| Component | Responsibility |
|---|---|
| API | Authentication/authorization, resource CRUD, validated configuration, run trigger, status and history |
| Scheduler | Locate due checks, establish unique scheduled slot, enqueue jobs with idempotent identity |
| Worker | Acquire run lease, apply timeout/concurrency, run check using connector, persist results |
| Connector | Discover metadata, type mapping, safe SQL rendering/execution, scalar metrics, capability declaration |
| Profiler | Select eligible metrics, compile/batch bounded queries, persist timestamped observations |
| Quality evaluator | Typed check definitions and result evaluation independently of database dialect |
| Anomaly engine | Historical baseline with minimum sample size and reproducible scoring |
| Reconciliation | Align comparable scopes and compute count/aggregate deltas and tolerances |
| Schema monitor | Normalize snapshots for comparison while retaining original types |
| Incident service | Fingerprint failure, lifecycle, evidence and recovery; enqueue alert through outbox |
| Notification worker | Email/webhook delivery, bounded retry and outcome logging |
| Web UI / CLI | Asset discovery, configuration, results, investigation and API access |

## 3. Proposed repository structure
```text
dataguard/
  AGENTS.md
  README.md
  docs/
  backend/
    pyproject.toml
    dataguard/
      api/
      domain/
      application/
      connectors/
      checks/
      profiling/
      anomaly/
      reconciliation/
      persistence/
      workers/
      notifications/
      security/
    migrations/
    tests/
  frontend/
    src/
    tests/
  deploy/
    compose.yaml
    .env.example
  scripts/
```
Structure is illustrative; avoid creating empty modules merely to match the tree. Resolve package layout, dependency tooling and frontend build choices during M0.

## 4. Key persistence entities
| Entity | Important fields / constraints |
|---|---|
| source_connection | id, display name, engine, host/config, encrypted secret/reference, enabled, owner, timestamps |
| dataset | id, source_id, namespace/database/schema, table, owner, monitored, freshness config; unique canonical identity per source |
| schema_snapshot | dataset_id, observed_at, canonical schema, original types, fingerprint |
| check_definition | id, dataset_id, type, active, severity, owner, schedule_id |
| check_version | check_id, version, validated config, scope, created_at; immutable, unique (check,version) |
| schedule | timezone, cron/interval, enabled, next_due_at |
| execution_run | run_id, trigger, scheduled_slot, status, attempts, lease, timestamps, idempotency key |
| check_result | run_id, version_id, outcome, observed/expected, error code, duration, evidence; unique (run,version) |
| metric_observation | dataset, metric, scope/scope hash, period, measured_at, value, precision/method, run_id |
| reconciliation_definition | source/target dataset or controlled query, mapped metrics, filters, watermark, tolerance |
| reconciliation_result | definition/version, run, observations, deltas, outcome |
| incident | fingerprint, state, severity, affected asset, first/last occurrence, recovery/assignee |
| incident_event | incident, result, transition, actor, time, redacted evidence |
| notification_outbox | incident event, destination, delivery status, retry metadata; unique delivery identity |
| audit_event | actor, action, resource, time, redacted details |

Use UUID identifiers, UTC timestamps, validated JSONB for flexible versioned config, migrations and foreign keys. Choose precise numeric types for financial reconciliation; avoid accidental float comparison, account for nulls, Decimal scale and different engine semantics. Index due schedules, run history, metric time series and open incidents. Retention and deletion policy must be explicit.

## 5. Connector contract (conceptual)
```python
class Connector:
    def test_connection(self): ...
    def capabilities(self): ...
    def discover_datasets(self, scope): ...
    def describe_dataset(self, dataset): ...
    def execute_metric(self, request): ...
    def execute_readonly_scalar(self, request): ...
```
Requests carry validated identifiers, typed parameters, scope, timeout and budget; results carry value, precision, duration and evidence. Use dialect-specific identifier quoting and parameter binding, never string-concatenate user literals. Custom SQL needs parser/allowlist validation, a restricted DB account, timeout and output controls; SQL parsing alone is not a security boundary. Enforce source connection allowlists as appropriate; webhook targets also require egress and SSRF controls. Redact host secrets and sensitive error details.

Initial adapters: PostgreSQL (first vertical slice), ClickHouse, SQL Server. Support capabilities explicitly: metadata, exact/approximate distinct counts, regexp, partition filter, cancellation, limits. For ClickHouse distinguish physical rows and logical rows for engines such as ReplacingMergeTree; do not force FINAL by default. For SQL Server prefer parameterized native-driver queries and document ODBC driver prerequisites. For PostgreSQL use read-only transaction/session configuration where practical.

## 6. Scheduling / execution algorithm
1. Scheduler reads due slots, inserts unique run + queue intent in one transaction. Reconcile unsent intents after crash.
2. Dispatcher delivers run ID to broker; worker claims lease atomically and ignores completed duplicates.
3. Worker loads immutable check version and connector configuration; enforces per-source concurrency and timeout.
4. Execute metric queries (group compatible aggregates to reduce scans later); evaluate rules independently. Store observed/expected, method, error status and timings.
5. Atomically persist results, update incident state and create notification intents. Redelivery must not duplicate incidents or notifications.
6. Expired leases trigger controlled recovery; retries only for classified transient failures. Permanent validation failure is not retried as infrastructure error.
7. Mark unknown/check execution error visible. Cancellation is best-effort depending on driver and database.

## 7. Anomaly design
Start with simple rolling median and IQR. Configure historical window and minimum usable samples. Use same logical bucket/metric/version; do not include current point or known failed/corrupted observations in baseline by default. For zero IQR use explicit fallback (absolute tolerance or insufficient baseline); distinguish missing and zero. Persist baseline bounds, model version, sample count and observed point. Prefer partition-aware comparison; later add weekly seasonality, business calendars and configurable holidays. No ML/LLM required.

## 8. Reconciliation design
Phase 1: align source/target scope and cutoff; compare count and aggregates with explicit absolute or relative tolerances (define denominator and zero case). Counts are not proof of row-level agreement. Comparison may use mapped metrics for transformed tables. Phase 2: partition checksums and bounded key-level diff, handling nulls, canonical datatype encoding, collation, decimal scale, timestamp precision, duplicate keys and hash compatibility. Cross-engine snapshots are not automatically atomic: warn or skip when completeness/cutoff cannot be established.

## 9. API surface (proposed)
| Method / path | Purpose |
|---|---|
| GET /health/live, /health/ready | Liveness and dependency readiness |
| POST /api/v1/sources | Create connection |
| POST /api/v1/sources/{id}/test | Validate connection |
| GET /api/v1/sources/{id}/datasets | Browse discovered assets |
| GET /api/v1/datasets/{id}/profiles | Historical profiles |
| POST /api/v1/checks | Create versioned check |
| POST /api/v1/checks/{id}/runs | Trigger run; returns run ID |
| GET /api/v1/runs/{id} | Poll execution/results |
| GET /api/v1/datasets/{id}/metrics | Time-series observations |
| POST /api/v1/reconciliations | Configure reconciling datasets |
| GET /api/v1/incidents | Filter incidents |
| POST /api/v1/incidents/{id}/acknowledge | Acknowledge |
| POST /api/v1/incidents/{id}/resolve | Resolve with evidence/note |

CRUD, pagination, status codes, auth and versioning finalized before implementation. API returns sanitized metadata, never credential values.

## 10. Deployment and security
Compose services: frontend, API, scheduler, worker, internal PostgreSQL, Redis (notification worker may share Celery initially). Persist PostgreSQL; broker is not durable truth. Use health checks, explicit migration step, network segregation, TLS in production, scoped credentials, secret env/file injection, backups and resource caps. No mandatory external services. Separate synthetic source DB from internal store in development. Export structured logs and basic metrics for DataGuard itself, not a general infra monitoring product.

## 11. Verification
Unit tests for metric semantics, evaluators, schemas, idempotency and secrets redaction; integration tests per actual source engine with synthetic fixtures; API auth/permissions tests; end-to-end schedule/check/incident lifecycle; outage/retry tests; Compose clean install/restart; performance benchmark on representative time/partition scopes. Include tests for empty datasets, nulls, duplicate keys, type changes, timezones and decimal tolerance.
