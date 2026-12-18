---
uid: UDIS-001
title: "Platform foundation (P1): FastAPI skeleton, metadata store, registry, auth, deploy"
status: in_progress
severity: info
assignee: command-code
created: 2026-12-18
updated: 2026-12-18
labels: []
area: api
---

# UDIS-001: Platform foundation (P1): FastAPI skeleton, metadata store, registry, auth, deploy

## Problem / What happened

The repo has governance + docs only (Phase 0). The approved structured-project plan
(`docs/plans/2026-12-18-structured-project-plan.md`) defines P1 as the first code chunk: a secure
FastAPI foundation so a project administrator can register projects and data sources (FR-01,
FR-02), with tenant isolation and audit from day one.

## Expected

A deployable FastAPI service with: app factory + `UDIS_*` env config (pydantic-settings), structured
JSON logging + request IDs, async SQLAlchemy 2.x + Alembic metadata store (projects, data_sources,
policies, sessions, audit_events, sync_state, glossary_terms), project/source registry with
secret_ref indirection, signed-JWT passthrough auth + dev-mode API keys with tenant scoping on every
route, audit event writer, LLM provider protocol + deterministic FakeProvider, reserved in-network
connector contract, Docker Compose + Dockerfile + `.env.example`, and CI backend jobs (ruff, mypy,
pytest).

## Steps to reproduce / Scope notes

1. `docker compose up` from `deploy/` → backend healthy on `:8000`.
2. Register a project and data source through the admin API with a valid token.
3. Attempt the same with invalid/missing/expired tokens and without project scope → 401/403.

- P0 design artifacts (DB matrix, threat model, API contract doc) land as follow-up issues; this
  issue covers P1 code only.
- Connectivity testing of registered sources (FR-03) is deferred to P2 (gateway); P1 records
  activation status only.
- `backend/tests/` for unit tests; root `tests/` for integration/e2e comes with P2+.
- Dependencies approved via the structured-project plan; license review recorded in the session log.

## Acceptance criteria

- [ ] FastAPI app starts; `/healthz` and `/readyz` respond.
- [ ] Admin API can create/list/update projects and register/list sources; secret_ref never holds
      credentials and is never logged.
- [ ] JWT verification enforces signature/issuer/audience/expiry; dev API keys work only outside
      production; project-scope mismatch → 403.
- [ ] Audit events written for admin actions and chat attempts.
- [ ] `ruff check`, `ruff format --check`, `mypy backend` (strict), `pytest -q` all green.
- [ ] `deploy/docker-compose.yml` runs migrations + backend; CI backend job runs on PR.

## Solution

<!-- Fill when solved. What changed, by subsystem. Link commits/PRs. -->

## Verification

<!-- Checks run + results. E.g. lint-docs pass, pytest 12 passed, manual read-only check. -->

## Follow-ups

<!-- Remaining risks / next steps for the next agent. -->
