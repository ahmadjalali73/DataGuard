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
Planning stage, 2026-12-18. No application code, deployed service, tests or validated benchmarks yet. All design decisions are proposed unless otherwise stated.

## Proposed stack
FastAPI, Python, React/TypeScript, PostgreSQL, Celery, Redis, Docker Compose. Initial monitored databases: PostgreSQL, ClickHouse and SQL Server. Native adapters isolate dialect differences. No required cloud services.

## Start with Codex CLI
Extract this starter pack into a new empty directory (preserving the docs directory), then run:

```bash
git init
codex login
codex
```

First prompt:
> Read AGENTS.md and all project documentation. Summarize the scope, identify ambiguities and give a phased implementation plan for M0/M1 with acceptance criteria. Do not write application code until I approve that plan.

Resume local development using `codex resume --last`. Commands here are for Codex, not DataGuard; no DataGuard installation command exists yet.

## Documentation
- [Product requirements](docs/PRD.md)
- [Technical architecture](docs/ARCHITECTURE.md)
- [Roadmap](docs/ROADMAP.md)
- [Competitor analysis](docs/COMPETITORS.md)
- [Architecture decisions](docs/DECISIONS.md)
- [Progress and handoff](docs/PROGRESS.md)

## License and name
Undecided. The name is a working title; check availability before publication. Review third-party licenses before reuse. No competitor code has been incorporated.
