# DataGuard — architectural decision register

Version 0.1. All decisions below are proposed defaults from the conversation, pending explicit approval. Codex should not silently change them. Preserve prior decisions when superseding and record date, status, alternatives, rationale and consequences.

| ADR | Status | Decision | Rationale / consequence |
|---|---|---|---|
| 001 | Proposed | Self-hosted first, single organization | Sensitive data and on-prem focus; avoid SaaS multi-tenancy complexity initially. |
| 002 | Proposed | Three pillars: quality, anomaly detection, reconciliation | Coherent reliability product; avoid turning into a full catalog/orchestrator. |
| 003 | Proposed | Python/FastAPI + React/TypeScript | Existing team skills and typed API/front-end boundaries. |
| 004 | Proposed | PostgreSQL internal store only | Simplifies install, transactions and migrations. Add ClickHouse internal analytics only if benchmarks justify. |
| 005 | Proposed | Celery/Redis + single scheduler | Independent background processing and retries; persistent run state/outbox required. APScheduler is a candidate; prevent duplicate scheduled runs. |
| 006 | Proposed | Adapter interface, first PG vertical slice then ClickHouse/SQL Server | Establish behavior on one source before repeating; preserve equal first-class target support by MVP. |
| 007 | Proposed | Read-only credentials, DB-side bounded queries | Protect monitored production systems; no automatic production repairs. |
| 008 | Proposed | Metadata/metrics by default, not raw records | Privacy and smaller storage footprint; later row-level evidence needs explicit opt-in and governance. |
| 009 | Proposed | Static checks plus simple explainable baselines | Reliable, testable first implementation; advanced models and AI later. |
| 010 | Proposed | UI, API and YAML share validated versioned rule model | Reproducibility and GitOps; define source of truth/import conflict policy in M0. |
| 011 | Proposed | Aggregate reconciliation first, record diff later | Reduces complexity and data movement; not proof of row-level consistency. |
| 012 | Proposed | Docker Compose first | Local development and self-hosted pilot; Kubernetes later if demanded. |
| 013 | Proposed | Explicit outcome vs execution state | Prevent false claims of healthy data when queries cannot complete. |
| 014 | Proposed | Incidents deduplicated by asset/check/version or stable fingerprint | Reduce alert fatigue; define recovery behavior and notification policy in M0/M3. |
| 015 | Proposed | No mandatory cloud, LLM or outbound telemetry | Portability and confidentiality. Optional external integrations must be explicit. |

## ADR 016 — Local M1 execution and source configuration

- Date: 2026-12-28
- Status: Accepted for M1
- Decision: Use Python 3.12 with a committed uv lockfile, PostgreSQL 16 for internal state and the synthetic source, Alembic migrations, and psycopg for source access. Configure the demo source through the process environment and expose the API on loopback in Compose. A manual request executes one bounded check synchronously and saves its result before returning a run ID.
- Alternatives: A worker and queue, editable connection records, and authenticated administration from the first milestone.
- Rationale: A single request verifies the connector, evaluator, and persistence path before introducing queue or credential storage behavior.
- Consequences: The demo API is local. Results contain the evaluated threshold and scope. Credentials are only injected into the process for this fixture. Source management, application authentication, secret storage, and queued execution remain separate milestone work. Internal PostgreSQL remains the source of truth for results.

## Open decisions
- License and community/enterprise boundary; working name availability.
- Auth implementation and identity provider integration (OIDC/LDAP may be later).
- Dependency management, supported runtime/engine versions, SQL Server ODBC prerequisites.
- Scheduler/migration library versions, run lease recovery and queue outbox implementation.
- YAML edit/import conflict behavior and schema evolution/versioning.
- Retention, backups, key provisioning/rotation, egress policy.
- Reconciliation zero-denominator and snapshot-alignment rules; baseline tunables.
- Initial pilot data sizes, resource limits and acceptable false positive rates.

## New ADR template
- ID / title:
- Date:
- Status: Proposed / Accepted / Superseded / Rejected
- Context:
- Decision:
- Alternatives:
- Rationale:
- Consequences and risks:
- Tests or evidence:
- Supersedes:
