# docs/audits — Safety / Security / Perf / Release Audits

Append-only. Never rewrite an audit after it is logged — add a follow-up file.

- **File:** `docs/audits/YYYY-MM-DD-<slug>.md` (e.g. `2026-12-20-tenant-isolation-probe.md`).
- **Template:** [`TEMPLATE.md`](./TEMPLATE.md).
- Required for: any safety incident (AGENTRULES.md §7), adversarial runs (injection corpus,
  cross-tenant probes, SQLi), perf/soak results, release sign-offs.
- Link the `UDIS-XXX` issue(s) it opens/closes. Record tool versions, commit SHA, and raw-evidence
  paths (redacted).
