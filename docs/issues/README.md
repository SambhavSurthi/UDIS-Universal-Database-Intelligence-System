# docs/issues — Canonical tracker (UDIS-XXX)

`docs/issues/` is the source of truth. GitHub Issues mirror it both ways via workflows.

## Lifecycle

```text
open → in_progress (assignee set) → review (PR open) → closed (merged+verified, moved to solved/)
```

- **File:** `docs/issues/UDIS-XXX-<kebab-title>.md` (UID = `UDIS-` + zero-padded number).
- Next UID = max existing (including `solved/`) + 1. Races rename via `git mv`.
- Template: [`TEMPLATE.md`](./TEMPLATE.md). Fill frontmatter + all sections.
- Branch: `<handle>/UDIS-XXX-short-desc` off `origin/main`. Every commit references the UID.
- Assignment-before-solve is mandatory (AGENTRULES.md §5.1): `assignee` + `in_progress` BEFORE any
  fix.
- Solution goes in `## Solution`; then `git mv` to `solved/` with `status: closed`.
- PR body must say `Closes docs/issues/UDIS-XXX-*.md`.

## Severity rubric

| Severity   | Meaning                                                            | Example                              |
| ---------- | ------------------------------------------------------------------ | ------------------------------------ |
| `critical` | Safety bypass, data loss, secret leak, tenant leakage, main broken | Policy allows unapproved write       |
| `high`     | Core flow broken, no workaround                                    | Chat API down, auth bypass           |
| `medium`   | Flow degraded, workaround exists                                   | Subtitle-like retry fixes; slow sync |
| `low`      | Polish, typo, non-blocking                                         | Wording, spacing                     |
| `info`     | Task / question / proposal                                         | Plan request, new guide              |

## Areas (UDIS subsystems)

`api / orchestrator / registry / gateway / schema / semantic / retrieval / planner / compiler / policy / verifier / renderer / sessions / audit / widget / connectors / llm / db / infra / docs / security / privacy / eval / branding`

## Automation

- `sync-github-to-md.yml`: GitHub Issue `opened` → creates `docs/issues/UDIS-XXX-*.md` on `main`.
- `sync-md-to-github.yml`: `docs/issues/UDIS-*.md` push/PR → creates/updates GitHub Issue.
- `auto-move-solved.yml`: PR merge with `Closes docs/issues/UDIS-XXX` → `git mv` to `solved/`.
- Linters: `node scripts/lint-issues.mjs --stale-days 30` (CI), `lint-logs`, `lint-docs`.
