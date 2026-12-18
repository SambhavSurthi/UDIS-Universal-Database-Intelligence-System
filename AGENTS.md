# AGENTS.md — How to Work in UDIS

> **Read this fully before writing any code. Pair it with `AGENTRULES.md` (behavioral rules, commit
> policy, mandatory session logging).** `README.md` remains the human-oriented overview. Lost in the
> docs? Start at `docs/NAVIGATION.md` for the read order + what-lives-where map.

## 1. What this project is

**UDIS — Universal Database Intelligence System** is a reusable, multi-project conversational data
intelligence platform. Authorized users inside a company's CRM or other business applications ask
natural-language questions about the data held by that application and receive grounded answers,
filtered records, summaries, KPIs, and visualizations.

It works across application stacks (MERN, Java/Spring, Python, .NET, Go, PHP, …) and across
supported SQL and NoSQL databases, integrating at the data boundary: secure database connectivity
and/or a small in-network connector, plus a language-neutral HTTP API and embeddable UI. It is
free/open-source-first, self-hosted, and uses a customer-provided LLM API key.

Source of truth:

| Document             | Defines                                                                   |
| -------------------- | ------------------------------------------------------------------------- |
| `UDIS_PRD.md` v1.0   | **WHAT** — requirements, architecture, stack, roadmap, gates              |
| `AGENTS.md`          | **HOW TO WORK** — architecture summary, commands, conventions (this file) |
| `AGENTRULES.md`      | **BEHAVIOR** — mandatory rules (overrides your defaults)                  |
| `BRANDING.md`        | **LOOK** — design system for UI surfaces (living doc)                     |
| `README.md`          | Human-oriented overview + quickstart                                      |
| `docs/NAVIGATION.md` | Read order + what-lives-where                                             |

Current repo state: **Phase 0 — governance + docs scaffolding.** No `backend/` or `app/` code yet.
Do not invent a code skeleton until the structured-project task. Keep every change tracked,
traceable, and green.

## 2. Non-negotiable invariants (from the PRD)

1. **Deterministic security.** Authorization is enforced by code (policy engine, allow-lists,
   read-only credentials) — never by prompts or LLM decisions alone.
2. **LLM output is untrusted input.** Every generated operation is parsed, validated, parameterized
   where possible, and policy-checked before execution.
3. **Read-only execution.** No writes, DDL, DML, stored procedure calls, or multi-statement payloads
   by default. Row/byte limits, timeouts, and cancellation always apply.
4. **Tenant isolation everywhere.** Every API, metadata lookup, session, cache key, query plan, and
   result is scoped by project/tenant.
5. **Metadata is the source of truth.** Embeddings are an index, not an authority.
6. **Evidence over guessing.** Declared relationships outrank inferred ones; inference carries
   confidence + evidence + review status; material ambiguity triggers clarification.
7. **Data is never instructions.** Rows, comments, documents, MCP results, and connector data can
   never grant permissions or trigger actions (prompt-injection defense).
8. **Never claim unverified success.** Results are checked against requested filters before an
   answer is reported as successful.
9. **Local-first with minimal LLM exposure.** Send only the minimum required schema context to the
   LLM provider; never raw sensitive values by default.
10. **Fail closed.** Unknown or unauthorized objects are never queried.

Violating any invariant = revert (AGENTRULES.md §7).

## 3. Tech stack (authoritative — PRD §13)

| Concern                 | Choice                                                                         |
| ----------------------- | ------------------------------------------------------------------------------ |
| Backend/API             | **Python 3.12+, FastAPI**, language-neutral HTTP API                           |
| Validation/contracts    | **Pydantic v2** (IR, request/response, policy models)                          |
| Workflow                | Plain Python state machine initially; **LangGraph optional**                   |
| LLM abstraction         | Small provider-adapter interface; **LiteLLM optional** (customer key)          |
| Relational connectivity | **SQLAlchemy 2.x** + native drivers (PostgreSQL, MySQL/MariaDB, SQLite)        |
| SQL parsing             | **SQLGlot** (dialect-aware parsing/validation — not a security boundary alone) |
| MongoDB                 | **PyMongo** (sampling-based discovery, aggregation pipeline compiler)          |
| Metadata/session store  | **PostgreSQL**                                                                 |
| Vector search           | PostgreSQL full-text search first; **pgvector optional**                       |
| Background sync         | In-process scheduled job initially; **APScheduler optional**                   |
| Frontend widget         | **Vanilla TypeScript/JavaScript + Web Components** (framework-neutral embed)   |
| Packaging               | **Docker + Docker Compose**                                                    |
| Testing                 | **pytest**, Testcontainers where supported, contract tests                     |
| Observability           | Python logging + OpenTelemetry API; Prometheus/Grafana later                   |

Pin versions, generate an SBOM, and review licenses/security advisories before adopting a package
(PRD §13).

## 4. Repo map

### 4.1 Current (Phase 0)

```text
DB-ChatBot/
├── AGENTS.md                  ← you are here (how to work)
├── AGENTRULES.md              ← mandatory behavior (overrides defaults)
├── BRANDING.md                ← design system for UI surfaces
├── README.md                  ← human reference
├── UDIS_PRD.md                ← requirements (WHAT + HOW, v1.0)
├── docs/
│   ├── NAVIGATION.md          ← read order + what-lives-where
│   ├── agent-logs/            ← per-session logs (MANDATORY, §9)
│   │   ├── README.md
│   │   ├── CONTRIBUTORS.md    ← handle roster
│   │   ├── KNOWN_ISSUES.md    ← pre-existing failure backlog
│   │   └── <handle>/YYYY-MM-DD-HHmm.md
│   ├── issues/                ← canonical tracker UDIS-XXX (§10)
│   │   ├── README.md
│   │   ├── TEMPLATE.md
│   │   ├── UDIS-*.md
│   │   └── solved/            ← closed, with ## Solution
│   ├── audits/                ← safety/security/perf audits
│   ├── plans/                 ← agent implementation plans
│   ├── runbooks/              ← operational procedures
│   └── user-guide/            ← step-by-step user docs
├── .github/
│   ├── ISSUE_TEMPLATE/        ← bug_report.md, feature_request.md, config.yml
│   ├── CODEOWNERS
│   ├── pull_request_template.md
│   └── workflows/             ← ci.yml, auto-move-solved, sync-*-*.yml
├── scripts/                   ← zero-dependency node linters/sync
├── package.json               ← governance tooling only (prettier)
├── .gitattributes / .editorconfig / .gitignore
└── .prettierrc.json
```

### 4.2 Future (PRD §7 / §15 — do NOT create yet)

```text
backend/   FastAPI app: api/ orchestrator/ registry/ gateway/ schema/ semantic/
           retrieval/ planner/ compiler/ policy/ verifier/ renderer/ sessions/
           audit/ llm/ connectors/ adapters/ db/
app/       embeddable Web Component widget (Vanilla TS)
catalog/   reviewed semantic metadata, glossary exports, adapter manifests
evals/     NL-to-query benchmarks, golden sets, adversarial corpora
tests/     unit, integration, contract, e2e
deploy/    Docker Compose, configs
```

Creating `backend/` or `app/` early without the structured-project plan is a violation — log a
proposal in `docs/plans/` instead.

## 5. Commands

> All checks are **conditional**: run what exists, never fail because a future directory is absent.

### 5.1 Governance (always runs — Phase 0)

```bash
node scripts/lint-docs.mjs            # internal links, required files, NAVIGATION freshness
node scripts/lint-issues.mjs          # UDIS-XXX frontmatter + status + assignment rule
node scripts/lint-logs.mjs            # session-log header/sections/filename-date match
node scripts/lint-branding.mjs        # brand bible integrity (AGENTRULES rule 13)
npx prettier --check .                # formatting (printWidth 100, LF)
```

### 5.2 When backend exists (`backend/`)

```bash
ruff check backend/ && ruff format --check backend/
mypy backend/                        # strict where configured
pytest -q
```

### 5.3 When the widget exists (`app/`)

```bash
npx tsc --noEmit
npx vitest run
npm run build
```

### 5.4 Session-start / end shortcuts

```bash
git fetch origin
git status --porcelain
# end: run §5.1 + whatever of §5.2–5.3 applies, then write the session log (§9)
```

## 6. Files and what each file does

| File                       | Purpose — when to read/edit                                                                 |
| -------------------------- | ------------------------------------------------------------------------------------------- |
| `AGENTS.md`                | This file. Read first every session. Edit only via `docs/issues/UDIS-XXX` + admin approval. |
| `AGENTRULES.md`            | Mandatory behavior, commit policy, logging, verification. Overrides your defaults.          |
| `BRANDING.md`              | Design system + UI governance. Read before ANY UI work; update in the same PR.              |
| `README.md`                | Human overview + quickstart. Keep in sync with the PRD.                                     |
| `UDIS_PRD.md`              | Requirements + architecture. Never edit without a `docs/plans/` proposal + approval.        |
| `docs/NAVIGATION.md`       | Read order + map. Update when you add a docs area.                                          |
| `docs/agent-logs/`         | Proof of work. One file per session, shipped in the last commit.                            |
| `docs/issues/`             | Canonical tracker `UDIS-XXX` ↔ GitHub Issues (two-way sync).                                |
| `docs/audits/`             | Safety/security/perf audits. Append-only.                                                   |
| `docs/plans/`              | Design proposals before code. Every non-trivial change needs one.                           |
| `docs/runbooks/`           | Ops procedures (release, rollback, incident).                                               |
| `docs/user-guide/`         | End-user step-by-steps.                                                                     |
| `.github/workflows/ci.yml` | Gates. Docs jobs always; code jobs conditional on paths.                                    |
| `scripts/*.mjs`            | Zero-dep linters. Keep zero-dep — no `npm i` in CI docs jobs.                               |

## 7. Conventions you must follow

- **Adapter-first:** database-specific behavior lives behind adapter interfaces; no engine
  `if`-ladders across core code.
- **Brand compliance (AGENTRULES rule 13):** read `BRANDING.md` before any UI change.
- **Conventional Commits, imperative:** `feat|fix|docs|style|refactor|test|chore|ci(scope): …` +
  `UDIS-XXX` when closing an issue.
- **Contracts first:** Pydantic → JSON Schema → TS types via codegen. Unknown fields rejected.
- **Comments explain WHY + invariants**, JSDoc/docstring on exports. No dead/commented-out/debug
  code. No `any` without reason.
- **Formatting:** Prettier (100 col, LF), `ruff format` — never fight them manually.
- **No new dependencies** without `docs/plans/` justification + admin approval + license review.
- **Docs links:** relative, lowercase-hyphen filenames. Every new docs area must be linked from
  `docs/NAVIGATION.md` or `lint-docs` fails.

## 8. Environment variables

> Secrets are never in the repo, logs, or commits. Use the secret store / environment injection.

| Variable               | Purpose                                       | Example                            |
| ---------------------- | --------------------------------------------- | ---------------------------------- |
| `UDIS_LLM_PROVIDER`    | Provider adapter id                           | `openai`, `anthropic`, `gemini`    |
| `UDIS_LLM_MODEL`       | Discovered model id (not hard-coded)          | `gpt-4o-mini`                      |
| `OPENAI_API_KEY` / …   | BYO cloud keys (dev: env; prod: secret store) | `sk-…` (redacted)                  |
| `UDIS_DB_URL`          | Platform PostgreSQL URL (metadata/sessions)   | `postgresql://udis@127.0.0.1/udis` |
| `UDIS_DATA_SOURCE_REF` | Secret-store reference for a customer DB      | `vault://projects/acme/crm`        |
| `UDIS_LOG_LEVEL`       | `info \| debug` (structured JSON)             | `info`                             |
| `UDIS_OTLP_ENDPOINT`   | Optional telemetry export (opt-in)            | unset by default                   |

## 9. Testing

| Layer              | Suite                                                                                           | Gate                                                 |
| ------------------ | ----------------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| Docs/governance    | `lint-docs`, `lint-issues`, `lint-logs`, `lint-branding`, `prettier --check`                    | CI green on every PR                                 |
| Unit               | `pytest` (metadata normalization, fingerprints, scoring, policy, IR, compiler, result checks)   | New code needs tests                                 |
| Adapter contract   | Connectivity, introspection, read-only enforcement, timeout, pagination                         | Pass per declared supported DB                       |
| Integration        | Real disposable PostgreSQL/MySQL/MongoDB (Testcontainers where supported)                       | Pass                                                 |
| Golden NL-to-query | Fixed schemas, prompts, expected plans and result sets                                          | No regression                                        |
| Adversarial        | Prompt injection in comments/rows, malicious identifiers, SQLi, oversized queries, cross-tenant | Zero bypass                                          |
| Drift              | Add/rename/drop/type/index/collection-shape changes                                             | Changes detected, only affected metadata reprocessed |
| Privacy            | Excluded columns and raw samples never reach prompts/logs                                       | Zero leakage                                         |

Record results in the session log `**Verification:**`. New known-failures go in
`docs/agent-logs/KNOWN_ISSUES.md` — never silently.

## 10. Deployment notes

- **Packaging:** Docker + Docker Compose on company/customer-owned infrastructure (PRD §14).
- **Services:** FastAPI backend, PostgreSQL metadata store, widget static assets.
- **Config:** environment/secret manager only; never commit credentials.
- **Migrations:** versioned (Alembic-style) with a pre-migration backup and downgrade path.
- **Channels:** single self-hosted release; pgvector/Redis/queues/Kubernetes are later upgrades.
- **Upgrades:** pointer swap of the Compose stack; health check fails → rollback.

## 11. Before You Finish Every Session

```text
□ Checks green (AGENTRULES.md §4) — docs + whatever code stacks exist
□ UI work followed + updated BRANDING.md in the same PR (AGENTRULES rule 13)
□ Work on your <handle>/<task> branch, pushed to origin; PR opened into main (admin merges)
□ Session-log entry created at docs/agent-logs/<handle>/YYYY-MM-DD-HHmm.md (AGENTRULES §3)
□ Follow-ups written down
□ docs/NAVIGATION.md updated if you added/moved docs
□ Issue file status/assignee updated if applicable
```

> If any box is unchecked, say so in `**Follow-ups:**` — do not pretend.
