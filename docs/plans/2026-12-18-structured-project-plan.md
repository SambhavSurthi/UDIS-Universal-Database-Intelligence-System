# Plan: UDIS structured project — complete build plan (P0–P8)

- **Issue:** umbrella plan; per-phase `UDIS-XXX` issues are filed as work begins (P0 first)
- **Author (handle/tool/model):** `command-code` / `command-code` / unspecified
- **Date:** 2026-12-18
- **Status:** approved (plan-mode review 2026-12-18; canonical copy in `~/.commandcode/plans/`)

## Goal / Non-goals

**Goal:** the structured-project plan required by AGENTS.md §4.2 before creating `backend/` or
`app/`. It covers the complete PRD roadmap (§20) with file-level detail for the immediate build
chunk (P0 design artifacts + P1 platform foundation).

**Non-goals (base release):** writes/DDL/DML against customer DBs, every DB engine on day one,
Redis/Kubernetes/distributed workers, training/fine-tuning models on customer data, replacing the
customer's auth system or BI stack. P8 upgrades are reserved via interfaces, not built now.

## Background (PRD refs)

UDIS is a self-hosted, database-agnostic conversational data-intelligence platform. Authorized users
inside a company's CRM or business apps ask natural-language questions about data in connected
databases and receive grounded, evidenced answers (rows, KPIs, charts) — without the source app
being rewritten and regardless of its stack (PRD §§1–3).

Core pipeline (PRD §9.1): normalize question → classify intent → retrieve relevant schema →
ambiguity/permission check → typed IR query plan → compile to dialect-specific operation →
parse/validate against schema + policy → execute read-only with limits → verify result against
requested filters → render structured answer with provenance.

Non-negotiables (AGENTS.md §2, the 10 invariants): deterministic security (policy engine, never
prompts), LLM output is untrusted input, read-only execution, tenant isolation everywhere, metadata
is source of truth (embeddings are only an index), evidence over guessing, data is never
instructions, never claim unverified success, minimal LLM data exposure, fail closed.

## Proposal

### Confirmed decisions (2026-12-18)

| Decision          | Choice                                                                                                   |
| ----------------- | -------------------------------------------------------------------------------------------------------- |
| First build chunk | P0 design artifacts + P1 platform foundation (PRD §20 order)                                             |
| Admin surface     | Provisioning API in P1; minimal React/shadcn/ui console lands with P3 review screens                     |
| LLM adapter       | Provider-agnostic interface + deterministic FakeProvider; first real adapter = OpenAI-compatible (httpx) |
| Auth              | Signed JWT passthrough (issuer/audience/expiry/project checks) + dev-mode API keys                       |

**Current state:** Phase 0 governance + docs complete. No git repo initialized yet. No `backend/`,
`app/`, `tests/`, `evals/`, `deploy/`, `catalog/` directories exist.

### Architecture (modular monolith)

One FastAPI app, adapter interfaces, PostgreSQL metadata store. Customer DBs stay authoritative —
UDIS never copies full datasets.

```text
CRM / web / mobile app (any stack)
    ↕  HTTPS REST (signed user token)  or  embeddable Web Component widget
UDIS API (FastAPI)
    ├── api/            routes: /v1/projects/{id}/chat, admin provisioning, health
    ├── auth/           JWT passthrough verification, dev API keys, tenant scoping
    ├── orchestrator/   deterministic conversation state machine (P5)
    ├── registry/       project + data-source registry (P1)
    ├── gateway/        DB adapters + safe read-only executor (P2)
    ├── schema/         discovery, snapshots, fingerprints, profiling, drift (P3)
    ├── semantic/       descriptions, glossary, value profiles (P3)
    ├── retrieval/      relevant-schema selection: FTS + graph expansion (P4)
    ├── planner/        typed IR (Pydantic v2) (P4)
    ├── compiler/       IR → SQL (SQLGlot) / MongoDB aggregation pipeline (P4)
    ├── policy/         allow-lists, read-only rules, row/byte limits (models P1, engine P4)
    ├── verifier/       result-vs-filter checks, truncation/zero-match distinction (P5)
    ├── renderer/       text, tables, KPIs, validated chart specs (P5)
    ├── sessions/       PostgreSQL-backed conversation state (P5)
    ├── audit/          audit event writer (P1)
    ├── llm/            provider protocol + FakeProvider (P1), OpenAI-compatible (P4)
    ├── connectors/     reserved in-network connector contract (P1), impl deferred
    └── db/             async SQLAlchemy 2.x, Alembic migrations
Platform metadata store (PostgreSQL): projects, sources, snapshots, policies, sessions, audit
Connected customer data sources: PostgreSQL / MySQL / SQLite (dev) / MongoDB
```

### Data model (PRD §8.8 + runtime entities)

| Entity                 | Key fields                                                                                                         |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------ |
| `projects`             | id, name, status, configuration_version                                                                            |
| `data_sources`         | id, project_id, engine, endpoint_ref, database_name, capabilities, **secret_ref** (never creds), status            |
| `schema_snapshots`     | id, source_id, created_at, fingerprint, completeness_status                                                        |
| `schema_objects`       | id, snapshot_id, namespace, name, object_type, description, classification                                         |
| `fields`               | id, object_id, path, name, data_type, nullable, sensitivity, profile_ref                                           |
| `relationships`        | id, snapshot_id, source_field, target_field, edge_type (declared/inferred), confidence, evidence, review_status    |
| `semantic_definitions` | id, object_or_field_id, description, synonyms, business_type, confidence, provenance                               |
| `policies`             | id, project_id, user/role scope, allowed objects/fields, row_limits, query_rules                                   |
| `sync_state`           | source_id, last_success, fingerprint, errors, next_sync_at                                                         |
| `sessions`             | id, project_id, user_id, state, timestamps                                                                         |
| `audit_events`         | id, project_id, user_id, event_type, query_fingerprint, policy_outcome, row_count, latency (no raw sensitive rows) |
| `glossary_terms`       | id, project_id, term, definition, synonyms                                                                         |

### API contract (PRD §11)

- `POST /v1/projects/{project_id}/chat` — Bearer signed-user-token; body
  `{session_id, message, locale}`; response per §11.2 (status, message, data.columns/rows,
  returned_count, total_count, has_more, warnings, suggestions, visualization spec, provenance).
- Admin (P1): `POST /v1/admin/projects` (FR-01), `POST /v1/admin/projects/{id}/sources` (FR-02),
  `GET /v1/admin/projects`, `GET /v1/admin/sources/{id}/status`. Connectivity test + read-only
  verification before activation (FR-03).
- Admin (P3): `POST /v1/admin/sources/{id}/discover`, relationship/semantic-def review endpoints
  (FR-20).
- `GET /healthz`, `GET /readyz`.
- Never trust user_id/tenant/role from an editable body — always from the verified token (PRD
  §11.1).

### Repo layout (target)

```text
backend/   FastAPI app (as above) + migrations/ + tests/
app/       widget: Vanilla TS Web Components (Vite, Vitest) — P6
admin/     React + Vite + shadcn/ui + Recharts console per BRANDING.md — P3
evals/     NL→query benchmarks, golden sets, adversarial corpora, fixtures — P0/P4/P7
tests/     integration + contract tests (Testcontainers)
catalog/   reviewed metadata + glossary exports — P3+
deploy/    docker-compose.yml, Dockerfiles, .env.example — P1
docs/      governance (existing) + per-phase docs/plans/ proposals
```

### Phase plan

**P0 — Discovery & design (immediate, docs + fixtures).** Supported-DB matrix, threat model,
data-model doc, API contract (OpenAPI-first), benchmark fixtures (demo CRM PostgreSQL seed:
customers/orders/employees/invoices + golden question set). Filed as `UDIS-XXX` issues; artifacts in
`docs/plans/` and `evals/fixtures/`. Exit gate: architecture + scope approved (this plan + admin).

**P1 — Platform foundation (immediate focus, code).**

- `git init` + baseline commit of governance docs; first PR to `main` (admin merges).
- `backend/` skeleton: `pyproject.toml` (ruff, mypy, pytest), FastAPI app factory, pydantic-settings
  config for `UDIS_*` env vars (AGENTS.md §8), structured JSON logging + request-ID middleware.
- `db/`: async SQLAlchemy 2.x + asyncpg, Alembic, initial migration (projects, data_sources,
  policies, sessions, audit_events, sync_state, glossary_terms).
- `registry/`: project + source CRUD, activation flow, secret_ref resolution interface (env/secret
  store; never in DB/logs).
- `auth/`: PyJWT signed-token verification (issuer/audience/expiry/project), dev-mode API key mode,
  tenant-scoping dependency enforced on every route.
- `audit/`: event writer; `llm/base.py` provider protocol + deterministic `FakeProvider`;
  `connectors/contract.py` reserved connector contract.
- `deploy/`: Docker Compose (postgres + backend), Dockerfile, `.env.example`.
- CI: extend `ci.yml` with conditional backend jobs (ruff, mypy, pytest).
- Dependencies (license-review each per AGENTRULES §5): fastapi, uvicorn, pydantic v2,
  pydantic-settings, sqlalchemy[asyncio], asyncpg, alembic, PyJWT, httpx; dev: pytest,
  pytest-asyncio, ruff, mypy, testcontainers.

Exit gate: project + data source can be registered securely; all checks green.

**P2 — Database gateway.** Adapter interface (connect/introspect/execute/cancel/health); PostgreSQL

- SQLite adapters first (SQLAlchemy dialect + native catalog), then MySQL, then MongoDB (PyMongo).
  Safe executor: read-only verification (SQLGlot AST check + read-only DB principal), parameterized
  values only, statement timeout, row/byte limits, cancellation, pagination. Adapter contract tests
  per supported engine. Exit gate: contract tests pass; 100% unsafe-operation rejection tests.

**P3 — Schema intelligence.** Discovery pipeline (PRD §8.1 steps 1–8), versioned snapshots +
per-object fingerprints, bounded profiling (aggregate-first, sampling limits, deny-lists, masking,
disable-sampling flag), heuristic relationship inference with evidence/confidence/review
(conservative thresholds; inferred edges never treated as declared), object classification (§8.5),
LLM-assisted semantic definitions (aggregate metadata only), incremental drift sync via in-process
scheduler. Admin review endpoints + minimal React/shadcn/ui console (BRANDING.md compliant, Recharts
for evidence). Exit gate: catalogue useful on fixtures; drift detected; only affected metadata
reprocessed.

**P4 — Query intelligence.** Question normalization (typos/aliases/entity/date parsing), schema
retriever (PostgreSQL FTS over names/comments/glossary + relationship-graph expansion +
permission-filtered ranking), typed IR (Pydantic v2, §9.2 — no raw fragments/functions/unbounded
scans), policy engine (allow-lists, read-only, limits), dialect compilers (SQL via SQLGlot
transpile+validate; MongoDB aggregation pipeline compiler), OpenAI-compatible LLM adapter for IR
drafting with structured outputs. Golden NL→query benchmarks + adversarial injection tests. Exit
gate: benchmark questions compile and execute safely; unsafe ops rejected deterministically.

**P5 — Conversation & results.** Deterministic orchestrator state machine, clarification/abstention
(§9.4), session manager with context carry-over, result verifier (filter semantics, zero-match vs
failure vs denial vs truncation), response renderer (text/tables/KPIs/validated chart specs,
provenance always). Exit gate: end-to-end chat flow works on supported cases; verification failures
detected.

**P6 — CRM integration.** Vanilla TS Web Component widget (`udis-chat`, message/table/KPI/chart
elements), brand tokens from BRANDING.md §2.5, WCAG 2.2 AA + keyboard + reduced-motion compliance,
token forwarding docs, at least one non-Python integration example. Widget receives data + validated
chart specs only — never executable HTML/JS. Exit gate: non-Python app integrates without backend
rewrite.

**P7 — Hardening.** Adversarial suite (injection in comments/rows, malicious identifiers, SQLi,
oversized queries, cross-tenant), privacy tests (excluded columns/raw samples never reach
prompts/logs), audit + retention controls, evaluation harness with precision/recall + cost tracking,
deployment guide + runbooks, load tests. Exit gate: release gates pass in staging (PRD §18).

**P8 — Deferred (not planned in detail).** Redis, worker queues, in-network connector agent, SQL
Server/Oracle/DynamoDB, Kubernetes, richer observability. Interfaces reserved now; built only when
scale/customer needs justify.

### Key technical decisions

- Async SQLAlchemy 2.x + asyncpg for metadata store; Alembic migrations; JSONB for snapshot
  fingerprints/evidence.
- LLM access only via provider protocol; FakeProvider drives all deterministic tests; first real
  adapter = OpenAI-compatible over httpx (no SDK lock-in), configurable base_url/model/key.
- Policy enforcement and arithmetic are deterministic code, never LLM decisions (invariant 1).
- Retrieval: PostgreSQL FTS first, pgvector optional later (embedding indexes descriptions only).
- Single-instance assumptions: in-process sync scheduler, bounded local cache optional, no Redis.
- Widget: plain custom elements, no framework; Vite build; tokens as CSS custom properties.
- Secrets: `secret_ref` in DB only; resolver reads env/secret manager; credentials redacted from
  logs/exceptions/responses.

## Alternatives considered

| Option                     | Pros                                 | Cons                                          | Why not                                                               |
| -------------------------- | ------------------------------------ | --------------------------------------------- | --------------------------------------------------------------------- |
| Vertical slice first       | Fast demo; early end-to-end feedback | Foundation rework; skips PRD gate order       | PRD §20 order is explicit; foundation is the risky part               |
| Gateway (P2) first         | Core differentiator early            | No registry/policy/auth to hold it            | Adapters need tenant scoping + policy from P1                         |
| API-only admin             | Less UI surface                      | Review workflow (FR-20) unusable for admins   | Relationship/semantic review needs a human screen; console is minimal |
| Full console from day one  | Complete admin UX                    | Big UI effort before any backend value        | BRANDING/§6 sourcing audit per component; defer to P3 need            |
| Anthropic-only LLM adapter | Strong structured outputs            | Locks dev/benchmarks to one vendor            | OpenAI-compatible covers OpenAI + local (Ollama/vLLM) via base_url    |
| Platform-managed login     | No external IdP dependency           | Duplicates identity; conflicts with PRD §11.1 | PRD mandates signed-token passthrough for CRM integration             |
| OIDC from the start        | Standards-based SSO                  | Extra IdP ops burden in P1                    | Passthrough tokens are sufficient; OIDC slots in later                |

## Safety / Policy impact

No new database operations against customer data in P0/P1 (metadata store only). Invariants applied
from day one: secret_ref indirection (no creds in DB/logs), tenant-scoped auth dependency on every
route, audit events written from P1, LLM provider interface exists but is only used via FakeProvider
until P4. The read-only execution guarantees arrive with the gateway (P2) and are gated by the
adversarial suite (AGENTRULES §4.1 self-check mandatory for every gateway/policy/planner/verifier
change).

## Migration / Rollout

- First Alembic migration creates the initial metadata tables; all later schema changes are
  versioned migrations with downgrade paths (AGENTS.md §10).
- Rollout: single Docker Compose stack; pointer-swap upgrade; health-check failure → rollback.
- Repo bootstrapping: `git init`, baseline commit of Phase-0 docs, first PR (admin squash-merges),
  then branch-per-phase work.

## Tests / Gates

- Every commit (AGENTRULES §4): governance linters + prettier always; ruff/mypy/pytest when
  `backend/` exists; tsc/vitest when `app/` or `admin/` exists.
- Unit (pytest): registry, auth, fingerprinting, scoring, IR validation, policy, compilers,
  verifier.
- Adapter contract + integration: Testcontainers (PostgreSQL; MySQL/MongoDB where supported).
- Golden NL→query, adversarial (zero bypass), drift, privacy suites in `evals/` + `tests/`.
- P1 verification: `docker compose up` → healthz green → register project/source via API → JWT and
  dev-key auth paths tested → `pytest -q` + ruff + mypy + governance linters all green.
- Release acceptance per PRD §18 (adapter matrix, discovery completeness ≥95% on fixtures, 100%
  unsafe-op rejection, tenant-isolation zero leakage, drift detection).

## Revision log

- 2026-12-18: initial version — complete P0–P8 plan approved via plan-mode review; four scope
  decisions confirmed (first chunk, admin surface, LLM adapter, auth model).
