# DataGuard — agent instructions

## Mission and source of truth
Build an original, lightweight, self-hosted data reliability and observability platform for small and medium data teams with on-premises or hybrid infrastructure. Read README.md and docs/PRD.md, ARCHITECTURE.md, ROADMAP.md, DECISIONS.md, and PROGRESS.md before implementing. COMPETITORS.md is research context, not a feature checklist. The PRD defines scope; accepted decisions constrain implementation; report contradictions before proceeding.

## Workflow
1. Inspect the repository, current progress and tests. Do not assume infrastructure exists.
2. Propose a small, testable plan with dependencies, risks, files and acceptance criteria. For the first session, plan only; await human approval before implementation.
3. Implement one milestone at a time; favor a thin end-to-end vertical slice over many empty abstractions.
4. Run relevant lint, type, unit and integration tests. Report commands, actual results and failures; never claim an unrun test passed.
5. Update PROGRESS.md and relevant documentation. Record important architectural decisions in DECISIONS.md with rationale, status and consequences.
6. Do not commit, push, deploy, install system-level software or modify external infrastructure without explicit approval. Never overwrite unrelated changes.

## Engineering conventions
- Python 3.12 proposed, FastAPI, Pydantic, typed interfaces; React + TypeScript frontend. PostgreSQL for product state, Celery + Redis for background execution, a single scheduler process. Docker Compose for local/self-hosted deployment.
- Keep API, domain logic, persistence, execution and connectors separate. Use explicit interfaces and dependency injection; avoid database-specific branching in domain logic.
- Prefer database-side aggregation and bounded queries to fetching raw data. Database connectors must handle dialect differences, escaping, typing, metadata capabilities, timeouts and cancellation where supported.
- Use read-only, least-privilege source accounts. Never run write/DDL statements against monitored databases. Treat custom SQL as untrusted; enforce permissions at the database, not just parsing. Reject unsupported/dangerous statements; constrain runtime and results.
- Encrypt credentials at rest, keep encryption keys outside database and repo; redact secrets from logs, errors and API responses. Never store real production data or credentials in fixtures or examples.
- Distinguish check failure (data violates expectation) from execution error (could not determine quality), skipped and insufficient history. Do not silently substitute one for another.
- UTC timestamps internally; explicit source timezone, schedule timezone, business date/partition and watermark semantics. Support integer date keys through configuration rather than assuming Gregorian dates.
- Idempotent scheduled jobs, bounded retries for transient errors, deduplicated notifications and explicit run state. Avoid unbounded scans and fan-out. Use deterministic synthetic test data.
- Prefer SQLAlchemy/Alembic for internal PostgreSQL persistence, native drivers for monitored sources, pytest, Ruff, frontend lint/type checks and reproducible dependency lockfiles. Specific library versions are to be selected and tested.
- No mandatory external cloud, LLM or telemetry. No direct cloning of competitor UI or proprietary source.

## Initial milestone
Read the docs, identify ambiguities, and present an implementation plan for M0/M1. The first implementation after approval should provide a Compose-based development environment, API health endpoint, migrations and minimal connector/check vertical slice using a synthetic PostgreSQL source. ClickHouse and SQL Server follow after the shared contract is validated.

## Definition of done
Acceptance criteria met; relevant tests pass or limitations are disclosed; no secrets or sample PII; migrations reproducible; README instructions work; changes reviewed against scope; progress and decisions updated.
