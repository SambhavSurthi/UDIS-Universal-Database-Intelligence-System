# UDIS — Universal Database Intelligence System

> **Conversational data intelligence for any application stack, any supported database.**

**Tagline:** _Ask your data anything. See the evidence._

> **For AI agents:** read `AGENTRULES.md` + `AGENTS.md` fully before writing any code. Lost? Start
> at `docs/NAVIGATION.md`. Human contributor? This README is your overview.

---

## 1. Vision

A reusable intelligence layer that sits beside any business application: it discovers and
understands the data source, safely turns natural-language questions into database operations,
verifies the result, and answers with evidence — without the source application being rewritten.

North-star test: _Can an authorized user ask a question and get a grounded answer that never exceeds
their permissions, never guesses a material definition, and always shows its provenance?_

## 2. What UDIS does (PRD summary)

- **Connects at the data boundary** to SQL and NoSQL databases regardless of the app's language or
  framework (direct read-only connection or in-network connector).
- **Discovers schema automatically** and maintains a versioned metadata model as schemas evolve.
- **Infers relationships** where foreign keys are absent, always with evidence, confidence, and
  review status.
- **Builds semantic understanding** of tables, fields, codes, and business terms via bounded
  profiling + optional documentation.
- **Retrieves only the relevant schema** for each question instead of sending the whole database.
- **Plans and compiles** a typed intermediate representation into database-specific, parameterized
  operations, executed only after deterministic policy checks.
- **Asks or abstains** when meaning, permission, mapping, or confidence is insufficient.
- **Verifies results** against the requested filters and reports truncation, limits, and freshness.
- **Returns structured answers** suitable for chat, tables, KPIs, and charts.
- **Integrates through REST + an embeddable widget**; optional SDKs later.

Full requirements: [`UDIS_PRD.md`](./UDIS_PRD.md).

## 3. Architecture at a glance

```text
CRM / web / mobile application (any technology)
        ↕  JavaScript widget or HTTPS REST API
UDIS API (FastAPI)  →  Conversation Orchestrator (deterministic state machine)
        ├── Project Intelligence Registry (catalog, snapshots, semantic profiles, graph)
        ├── Database Gateway (SQL/NoSQL adapters, safe executor)
        └── LLM Provider Adapter (customer API key)
        ↕
Connected customer data sources (PostgreSQL / MySQL / SQL Server / SQLite / MongoDB / …)
Platform metadata store (PostgreSQL): projects, sessions, policies, audit, glossary
```

Modular monolith first: one FastAPI application with separately testable modules and adapter
interfaces. Customer databases stay authoritative; UDIS never copies full datasets.

## 4. Tech stack

| Layer          | Choice                                                        |
| -------------- | ------------------------------------------------------------- |
| Backend/API    | Python 3.12+, FastAPI, Pydantic v2                            |
| Data access    | SQLAlchemy 2.x + native drivers, PyMongo, SQLGlot             |
| Metadata store | PostgreSQL (full-text search first, pgvector optional)        |
| LLM            | Provider-adapter interface (LiteLLM optional), BYO key        |
| Widget         | Vanilla TypeScript/JavaScript Web Components                  |
| Packaging      | Docker + Docker Compose                                       |
| Quality        | pytest, Testcontainers, contract + golden + adversarial tests |

Details + rationale: `AGENTS.md` §3 and `UDIS_PRD.md` §13.

## 5. Repo status — Phase 0

This repo currently contains **governance + docs only**. No `backend/` or `app/` code yet.

```text
AGENTS.md, AGENTRULES.md, BRANDING.md, README.md, UDIS_PRD.md
docs/ (NAVIGATION, agent-logs, issues, audits, plans, runbooks, user-guide)
.github/ (ISSUE_TEMPLATE, pull_request_template, workflows)
scripts/ (zero-dep node linters + sync)
package.json (prettier only)
```

Next: structured project scaffolding per the PRD roadmap (§20) via a `docs/plans/` proposal.

## 6. Contributor quickstart

```bash
# 1. Identity (once)
git config udis.contributor <your-handle>   # [a-z0-9-], rostered in docs/agent-logs/CONTRIBUTORS.md

# 2. Every session
git fetch origin
git checkout -b <handle>/<short-task> origin/main
# … work in granular Conventional Commits …
node scripts/lint-docs.mjs && node scripts/lint-issues.mjs && node scripts/lint-logs.mjs
npx prettier --check .

# 3. Prove it
# create docs/agent-logs/<handle>/YYYY-MM-DD-HHmm.md (AGENTRULES §3)
git push origin <handle>/<short-task>   # then open PR into main; admin squash-merges
```

Behavioral rules, commit policy, logging format, verification checklist: `AGENTRULES.md`.

## 7. Documentation map

| Path                 | For                                                         |
| -------------------- | ----------------------------------------------------------- |
| `docs/NAVIGATION.md` | Read order + what-lives-where                               |
| `docs/agent-logs/`   | Per-session proof-of-work (mandatory)                       |
| `docs/issues/`       | Canonical tracker `UDIS-XXX` ↔ GitHub Issues (two-way sync) |
| `docs/audits/`       | Safety / security / perf audits                             |
| `docs/plans/`        | Design proposals before code                                |
| `docs/runbooks/`     | Release / rollback / incident procedures                    |
| `docs/user-guide/`   | End-user step-by-steps                                      |

## 8. Roadmap (PRD §20)

`P0 discovery & design → P1 platform foundation → P2 database gateway → P3 schema intelligence → P4 query intelligence → P5 conversation & results → P6 CRM integration → P7 hardening → P8 upgrade path.`

## 9. Security & privacy (summary)

Deterministic policy enforcement, tenant isolation on every layer, read-only least-privilege
database users, secrets in a secret store only, LLM data minimization, prompt-injection defense
(database content is data, never instructions), and audit logs without raw sensitive rows.

## 10. License

TBD — decide before first distribution. Until then, all rights reserved; no redistribution.
