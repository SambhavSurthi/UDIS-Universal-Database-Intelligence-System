# Pull request

> Title convention (AGENTRULES.md §2): `type(scope, UDIS-XXX): imperative summary` — e.g.
> `fix(planner, UDIS-012): cap relationship expansion hops`. Docs-only work without an issue uses
> `docs(scope): …`. One concern per PR.

## Linked issue

<!-- docs/issues/UDIS-XXX-*.md (or `n/a — docs-only`) -->

Closes docs/issues/UDIS-XXX-*.md

## Plan

<!-- docs/plans/… link, or `n/a` with reason (trivial/docs-only). -->

## What changed (by subsystem)

-
-

## Safety self-check (check or N/A with reason)

- [ ] Read-only execution preserved; DDL/DML/multi-statement still rejected
- [ ] Tenant/project scoping on every query, cache key, session, result
- [ ] No untrusted-input → action path (rows/comments/docs/MCP = data only)
- [ ] LLM output still parsed, validated, parameterized, policy-checked
- [ ] Inferred relationships still carry evidence/confidence (never declared FKs)
- [ ] Result verified against requested filters before success is reported
- [ ] No secrets/customer data committed

## Checks

<!-- Mark each: pass / N/A + reason. Governance linters + prettier mandatory. Code stacks conditional per AGENTS.md §5. -->

- [ ] `node scripts/lint-docs.mjs` — pass
- [ ] `node scripts/lint-issues.mjs` — pass
- [ ] `node scripts/lint-logs.mjs` — pass
- [ ] `node scripts/lint-branding.mjs` — pass
- [ ] `npx prettier --check .` — pass
- [ ] `ruff check` + `pytest` — pass / N/A (no `backend/`)
- [ ] `npx tsc --noEmit` + `npx vitest run` — pass / N/A (no `app/`)
- [ ] `npm run build` — pass / N/A (no build-relevant change)

## Session log

<!-- docs/agent-logs/<handle>/YYYY-MM-DD-HHmm.md included in this PR -->

## Follow-ups for the next agent

-
-

<!-- Merge: admin squash-merges only. After merge, auto-move-solved relocates the issue file. -->
