# DataGuard — progress and session handoff

Last updated: 2026-12-18
Current milestone: M0 — design review
Implementation state: not started

## Completed
- [x] Initial product concept and target users.
- [x] Qualitative competitor landscape and candidate differentiation.
- [x] Proposed product scope, technical architecture and roadmap.
- [x] Initial documentation and Codex instructions.

## Pending
- [ ] Human review of PRD and proposed ADRs.
- [ ] Confirm scope, auth, dependency tooling, deployment and connector versions.
- [ ] Prepare and approve M0/M1 implementation plan.
- [ ] Establish repository, Compose dev environment, migrations, tests and API health.
- [ ] Implement PostgreSQL vertical slice against synthetic fixtures.
- [ ] Add ClickHouse/SQL Server, then remaining milestones per ROADMAP.md.

## Current assumptions
Self-hosted single-organization MVP; no external mandatory services; PostgreSQL internal metadata; no raw records retained by default; read-only sources. All proposed decisions can be revised with human agreement.

## Tests and verification
No software tests executed, because no application code exists. No benchmark or production deploy has occurred.

## Risks
- Connector semantics differ, especially ClickHouse logical rows and SQL Server permissions.
- Broad scans and many concurrent checks can harm production workload.
- Cross-database counts can be misleading without aligned watermarks/partitions.
- Anomaly detection can generate false positives from seasonality, incomplete loads and short histories.
- Rule-engine breadth and UI complexity can delay a small-team MVP.

## Next session
Ask Codex to read all docs and propose an M0/M1 plan. Require approval before code. The first implementation should be an end-to-end single-check slice; do not generate all eight long-term modules immediately.

## Session log template
| Date | Milestone | Changes / decisions | Tests and actual results | Blockers | Next action |
|---|---|---|---|---|---|
| 2026-12-18 | M0 | Starter documentation prepared; proposed scope recorded | Not applicable (no code) | Approval and open decisions | Plan M0/M1 |
