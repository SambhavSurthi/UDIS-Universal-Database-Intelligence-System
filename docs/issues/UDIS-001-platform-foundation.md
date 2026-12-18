---
uid: UDIS-001
title: "Platform foundation (P1): FastAPI skeleton, metadata store, registry, auth, deploy"
status: review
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
FastAPI foundation so a project administrator can register projects and data sources (FR-01, FR-02),
with tenant isolation and audit from day one.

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

- [x] FastAPI app starts; `/healthz` and `/readyz` respond.
- [x] Admin API can create/list/update projects and register/list sources; secret_ref never holds
      credentials and is never logged.
- [x] JWT verification enforces signature/issuer/audience/expiry; dev API keys work only outside
      production; project-scope mismatch → 403.
- [x] Audit events written for admin actions and chat attempts.
- [x] `ruff check`, `ruff format --check`, `mypy backend` (strict), `pytest -q` all green.
- [x] `deploy/docker-compose.yml` runs migrations + backend; CI backend job runs on PR.

## Solution

- `backend/`: FastAPI app factory (`app/main.py`) with lifespan, request-ID JSON logging middleware
  and registry-error → HTTP mapping. Config from `UDIS_*` env vars (`app/config.py`).
- `app/db/`: async SQLAlchemy 2.x engine/session + shared `utcnow` defaults; models per subsystem:
  registry (Project, DataSource), policy, sessions, audit, schema (SyncState), semantic
  (GlossaryTerm). Alembic `0001_initial` migration (async env.py, URL from `UDIS_DB_URL`).
- `app/api/`: `/healthz`, `/readyz`; admin provisioning API (projects CRUD, source
  register/list/activate/disable/status, policy get/put) with audit events + latency per action;
  `/v1/projects/{id}/chat` returning the §11.2 response contract (status `not_implemented` until
  P4/P5).
- `app/auth/`: PyJWT verification (HS256 dev default, RS256 supported) requiring
  signature/iss/aud/exp/sub; dev API keys via `UDIS_DEV_API_KEYS_JSON`, disabled in production;
  `require_admin` + `project_access` tenant-scoping dependencies; auth failures audited.
- `app/llm/`: provider protocol + deterministic FakeProvider. `app/connectors/`: reserved in-network
  connector contract.
- `deploy/`: Docker Compose (postgres:16 + backend, `alembic upgrade head` on start), Dockerfile,
  `.env.example`. CI: backend job (ruff, ruff format, mypy strict, pytest on 3.12).
- Test suite: `backend/tests/` — 26 tests over health, registry flow, auth (JWT + dev keys +
  production lockdown + tenant scoping), chat contract, audit trail, on SQLite/aiosqlite.

Commits: `2e5a3e4` (backend), `6282403` (deploy + ci).

## Verification

- `ruff check app tests migrations` — pass; `ruff format --check` — pass.
- `mypy app tests` (strict) — no issues in 46 source files.
- `pytest -q` — 26 passed (SQLite).
- `alembic upgrade head` + `downgrade base` against SQLite — pass (migration syntax verified).
- `docker compose -f deploy/docker-compose.yml config --quiet` — pass.
- Governance: `lint-docs` 43 files 0 errors, `lint-issues` 0 errors, `lint-logs` 0 errors,
  `lint-branding` ok, `prettier --check .` clean.
- Docker Compose end-to-end run (healthz + admin flow against PostgreSQL) is the admin's manual test
  — see PR description.

## Follow-ups

- Admin: manual verification with `docker compose up` (steps in the PR description), then merge.
- P0 design artifacts (DB matrix, threat model, data model, API contract doc, benchmark fixtures)
  and P2 gateway connectivity checks (FR-03) are next issues.
- License review: fastapi (MIT), uvicorn (BSD-3), pydantic/settings (MIT), SQLAlchemy (MIT), asyncpg
  (Apache-2.0), alembic (MIT), PyJWT (MIT), cryptography (Apache-2.0/BSD), httpx (BSD-3), aiosqlite
  (MIT), pytest (MIT), pytest-asyncio (Apache-2.0), ruff (MIT), mypy (MIT) — all open-source
  compatible; SBOM generation still deferred (PRD §13).
