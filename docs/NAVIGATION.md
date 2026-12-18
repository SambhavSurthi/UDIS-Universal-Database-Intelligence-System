# docs/NAVIGATION.md — Read Order + What-Lives-Where

> Start here when lost. This file is enforced by `scripts/lint-docs.mjs` — every docs area below
> must exist and be linked.

## Read order

### For every AI agent (mandatory, in order)

1. `AGENTRULES.md` — behavior, commit policy, logging, verification. Overrides your defaults.
2. `AGENTS.md` — architecture summary, commands, conventions, env, testing, deployment.
3. `BRANDING.md` — design system. **Mandatory before creating or modifying any UI**; update it in
   the same PR when UI patterns change.
4. `README.md` — human overview.
5. `UDIS_PRD.md` — requirements (WHAT) + architecture (HOW). Skim §§1–7, then deep-dive your
   subsystem.
6. `docs/agent-logs/CONTRIBUTORS.md` + `KNOWN_ISSUES.md` — who is who, what is already broken.
7. `docs/issues/README.md` — how to file/work/close `UDIS-XXX` issues.

### For humans (first day)

1. `README.md` → 2. `UDIS_PRD.md` §§1–6 → 3. `docs/user-guide/` → 4. `docs/plans/` (active
   proposals).

### For issue raisers

`.github/ISSUE_TEMPLATE/` (GitHub) **or** `docs/issues/TEMPLATE.md` (repo) → `docs/issues/README.md`
for severity + lifecycle.

## What-lives-where

| Path                                                          | Contains                                                          | Owner       |
| ------------------------------------------------------------- | ----------------------------------------------------------------- | ----------- |
| `AGENTS.md`                                                   | How to work (stack, cmds, map, conventions, env, testing, deploy) | admin       |
| `AGENTRULES.md`                                               | Mandatory behavior + proof-of-work                                | admin       |
| `BRANDING.md`                                                 | Design system (living)                                            | every agent |
| `README.md`                                                   | Human overview + quickstart                                       | admin       |
| `UDIS_PRD.md`                                                 | Requirements + architecture (change via plan + approval)          | admin       |
| `docs/NAVIGATION.md`                                          | This map                                                          | admin       |
| `docs/agent-logs/`                                            | Per-session logs `<handle>/YYYY-MM-DD-HHmm.md`, roster, backlog   | every agent |
| `docs/issues/`                                                | Tracker `UDIS-XXX-*.md` + `solved/` archive                       | every agent |
| `docs/audits/`                                                | Safety/security/perf/release audits                               | auditors    |
| `docs/plans/`                                                 | Design proposals (required before non-trivial code)               | every agent |
| `docs/runbooks/`                                              | Ops: release, rollback, incident                                  | maintainers |
| `docs/user-guide/`                                            | User step-by-steps                                                | every agent |
| `.github/`                                                    | Issue/PR templates + workflows                                    | admin       |
| `scripts/`                                                    | Zero-dep node linters + GitHub↔md sync                            | admin       |
| `backend/`, `app/`, `catalog/`, `evals/`, `tests/`, `deploy/` | **Future code — DO NOT CREATE YET**                               | —           |

## Adding a new docs area

1. Create `docs/<area>/README.md` explaining purpose + templates.
2. Link it in the table above.
3. Update `scripts/lint-docs.mjs` `REQUIRED` list if it must always exist.
