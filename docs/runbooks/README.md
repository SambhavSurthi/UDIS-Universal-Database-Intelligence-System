# docs/runbooks — Operational Procedures

Step-by-step procedures for things done TO the project, not IN the code.

| Runbook                     | When                                                   |
| --------------------------- | ------------------------------------------------------ |
| `release.md` (TBD)          | Cutting a self-hosted release, gate sign-off           |
| `rollback.md` (TBD)         | Post-upgrade health-check failure, migration downgrade |
| `incident.md` (TBD)         | Safety incident per AGENTRULES.md §7                   |
| `connector-triage.md` (TBD) | Data source connectivity / credential rotation         |

- **Template:** [`TEMPLATE.md`](./TEMPLATE.md). Every runbook needs preconditions, steps with
  expected outputs, rollback, and evidence to collect.
- Runbooks are tested: the author must have executed (or dry-run) every step before merging.
