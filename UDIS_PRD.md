**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

# **UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS)**

_Product Requirements Document (PRD) | Universal, database-agnostic conversational data
intelligence_

Document status: Draft for architecture review

Version: 1.0

Date: 18 December 2026

Product category: Enterprise AI / Natural-language data access

Working principle: Free and open-source software by default; customer-provided LLM API key;
self-hosted deployment on existing infrastructure.

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

## **1. Executive Summary**

Universal Database Intelligence System (UDIS) is a reusable, multi-project conversational data
intelligence platform. It allows authorized users inside a company's CRM or other business
applications to ask natural-language questions about the data held by that application and receive
grounded answers, filtered records, summaries, KPIs, and visualizations.

The platform is designed to work across projects built with different application stacks—MERN,
Java/Spring, Python, .NET, Go, PHP, and others—and across supported SQL and NoSQL databases. It must
not require the source application to be rewritten in Python or any particular framework. The
integration contract is based on secure database connectivity and/or a small in-network connector,
plus a language-neutral HTTP API and embeddable UI.

The initial release is a deliberately lean, single-deployment foundation. It includes core security,
tenant isolation, schema discovery, query planning, safe read-only execution, clarification, result
checks, and basic visualization output. Redis caching, distributed queues, Kubernetes, horizontal
scaling, and advanced high-availability operations are explicitly deferred. The design must expose
clean interfaces so these capabilities can be added later without replacing core modules.

All non-LLM software must be free/open-source and self-hostable. The customer supplies an LLM API
key. This does not make production infrastructure universally free: a server, storage, network,
backups, domain, and reliable hosting have real costs unless the company already owns the
infrastructure. Free-tier hosting is not a production guarantee.

## **2. Problem Statement**

An enterprise operates multiple applications, often built by different teams using different
languages, frameworks, database engines, naming conventions, and data models. Clients and internal
CRM users need to ask questions of the data without knowing SQL, collection structures, joins, or
application implementation details.

Today, each application may require custom reports, dashboards, endpoints, or developer-written
queries. This creates duplicated effort, slow turnaround, dependence on developers, and inconsistent
access to information. A generic chatbot that simply generates SQL is not sufficient: it can
misunderstand business meaning, select irrelevant tables, hallucinate relationships, expose
restricted information, or return technically valid but semantically incorrect results.

The product must provide a reusable intelligence layer that discovers and interprets each connected
data source, safely translates user intent into database-specific operations, verifies the returned
result, and presents it in a useful format— while remaining independent of the source project's
technology stack.

## **3. Product Vision and Goals**

### **3.1 Vision**

Make enterprise data accessible through natural language without requiring every application team to
build and maintain a separate AI chatbot.

### **3.2 Primary goals**

- Connect to supported SQL and NoSQL databases regardless of the language/framework used by the
  source application.

- Discover database structure automatically and maintain a versioned metadata model as schemas
  evolve.

- Infer likely relationships when explicit foreign keys or references are absent, while clearly
  distinguishing inferred from declared relationships.

- Build a useful semantic understanding of tables, fields, values, codes, and business terminology
  using bounded profiling and optional business documentation.

- Select only the schema context relevant to the current question rather than sending the entire
  database schema to the LLM.

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

- Generate safe, read-only, parameterized database operations and execute them only after
  deterministic policy checks.

- Ask concise clarifying questions or abstain when meaning, permissions, mapping, or query
  confidence is insufficient.

- Verify returned records against the user's filters and explain limitations, truncation, and data
  freshness.

- Return structured responses suitable for chat, tables, KPIs, and charts.

- Offer a simple integration path through REST APIs and an embeddable widget; provide optional SDKs
  for developer convenience.

- Keep the initial implementation self-hostable and free of paid infrastructure/software
  dependencies, except the LLM API usage supplied by the customer.

- Keep the architecture modular so caching, queues, scaling, additional database adapters, and
  enterprise deployment controls can be added later.

### **3.3 Non-goals for the initial release**

- Write, update, delete, schema migration, or administrative database operations.

- Guaranteed support for every database engine on day one.

- Automatic inference of undocumented business rules with no human review.

- Replacing a company's authorization system, CRM, BI platform, data warehouse, or master-data
  management system.

- Training or fine-tuning a foundation model on customer data.

- Guaranteed zero-cost hosting or unlimited free LLM usage.

- Distributed high availability, Kubernetes deployment, Redis caching, and horizontal autoscaling in
  the first milestone.

## **4. Users, Roles, and Use Cases**

| **Persona**               | **Need**                          | **Typical action**                                                           |
| ------------------------- | --------------------------------- | ---------------------------------------------------------------------------- |
| **CRM/client user**       | Get answers without SQL knowledge | “Show customers in Hyderabad<br>whose account status is active.”             |
| **Business analyst**      | Explore operational data          | “Compare monthly orders by region<br>for this quarter.”                      |
| **Project administrator** | Connect and configure a project   | Register a database, define access<br>policy, review inferred relationships. |
| **Application developer** | Embed the chatbot                 | Add a widget/API integration without<br>changing the application stack.      |
| **Security/data owner**   | Control access and audit usage    | Restrict salary columns and review<br>query audit records.                   |
| **Platform operator**     | Maintain the shared service       | Inspect connector health, schema<br>sync status, and model/API errors.       |

### **4.1 Example use cases**

- Filtered record retrieval: find users whose city is Hyderabad, salary is 15000, and name ends with
  “z”.

- Multi-table question: list customers with unpaid invoices and their account managers.

- Aggregation: calculate average order value by month.

- Exploration: explain which fields appear to represent customer status and show the evidence.

- Ambiguity: ask whether “recent customers” means created in the last 30 days or customers with a
  recent order.

- Visualization: show a monthly trend as a line chart when the result contains a meaningful time
  series.

- Unsupported request: explain that the connected source does not contain sufficient information to
  answer a question about a person's intent or an external fact.

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

## **5. Product Principles**

- Database-agnostic, not stack-agnostic by magic: connect at the data boundary, not by inspecting
  arbitrary source code.

- Metadata is the source of truth for structure; embeddings are an index, not an authority.

- Deterministic controls enforce security. Prompts and LLM decisions never enforce authorization.

- Declared relationships outrank inferred relationships. Inference carries confidence and evidence.

- Never silently guess a material business definition.

- Least privilege: read-only credentials, tenant scoping, column restrictions, row limits, timeouts.

- LLM-generated operations are untrusted input and must be parsed, validated,
  rewritten/parameterized where possible, and policy-checked before execution.

- Start as a modular monolith with explicit interfaces; split services only when scale or isolation
  requires it.

- Keep customer data local to the customer environment where possible; send only minimum required
  context to the LLM provider.

## **6. Scope and Platform Compatibility**

### **6.1 Unknown source application stack**

UDIS must not assume that a connected application is written in Python. A MERN, Java, Python, .NET,
Go, PHP, or mobile-backed application can integrate through the same HTTPS API. The chatbot does not
need access to the source repository or runtime merely to query its database.

The preferred integration contract is: (1) a platform administrator registers a project and one or
more data sources; (2) the customer provides a secure read-only database connection or deploys a
lightweight connector inside its private network; (3) the CRM embeds the JavaScript widget or calls
the language-neutral REST API; and (4) the CRM forwards the authenticated end-user identity and
tenant context using a signed, verifiable token.

### **6.2 Connection modes**

| **Mode**                    | **Description**                                                                                                                    | **When to use**                                                                           |
| --------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| **Direct connection**       | Platform connects to database over<br>private network/VPN/firewall allowlist<br>using read-only credentials.                       | Database is reachable from the<br>platform runtime.                                       |
| **In-network connector**    | A small outbound-only agent runs<br>inside the customer's network and<br>communicates with the platform over<br>authenticated TLS. | Database is private, inaccessible<br>inbound, or customer requires a local<br>data plane. |
|                             | Platform calls approved application<br>i                                                                                           | Business rules are only available in                                                      |
| **Application/API adapter** | endpoints or a customer-defined<br>query service.                                                                                  | application services, or direct DB<br>access is prohibited.                               |

The in-network connector should be a later implementation milestone if it expands the initial
delivery too much, but the adapter interface and connection contract must reserve for it from the
beginning. Never expose a database publicly just to make integration easier.

## **7. Proposed Solution Architecture**

CRM / WEB / MOBILE APPLICATION (any technology)

| JavaScript widget or HTTPS REST API

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

v UDIS API

- authentication / project resolution - user and tenant context - request validation / basic rate
  limits | v CONVERSATION ORCHESTRATOR (deterministic state machine / LangGraph optional) - intent
  and task classification - ambiguity and scope checks - relevant schema retrieval - query plan
  creation - policy gate - execution - result verification - response / chart specification |
  +----------------------+----------------------+ | | | v v v PROJECT INTELLIGENCE DATABASE GATEWAY
  LLM PROVIDER REGISTRY - SQL adapters customer API key - source catalog - NoSQL adapters via model
  abstraction - schema snapshots - API adapters - semantic profiles - safe executor - relationship
  graph - business glossary - permission metadata | v CONNECTED CUSTOMER DATA SOURCES PostgreSQL /
  MySQL / SQL Server / SQLite / MongoDB / other supported engines

PLATFORM METADATA STORE (PostgreSQL) - projects, connectors, schema snapshots, graph edges,
sessions, policies, audit events, query evaluations, glossary and sync state

Initial deployment should be a modular monolith: one FastAPI application with separately testable
modules and adapter interfaces. PostgreSQL stores platform metadata and sessions. The customer
databases remain the authoritative data stores. Do not copy full customer datasets into the
platform.

### **7.1 Core components**

| **Component**                  | **Responsibility**                                                                                  |
| ------------------------------ | --------------------------------------------------------------------------------------------------- |
| **Integration API and widget** | Language-neutral entry point, request/response contract,<br>streaming-ready design.                 |
| **Project Registry**           | Maps project/tenant to data sources, connector<br>configuration, policy, and schema version.        |
| **Database Gateway**           | Owns connection pooling, dialect/driver selection,<br>introspection, query execution, and timeouts. |
| **Schema Intelligence Engine** | Discovers metadata, profiles fields, infers candidate<br>relationships, detects drift.              |
| **Semantic Context Engine**    | Stores descriptions, value profiles, glossary terms,<br>aliases, and reviewed mappings.             |

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

| **Schema Retriever**             | Ranks and returns the smallest relevant set of<br>tables/fields/relationships for a question.               |
| -------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| **Query Planner and Compiler**   | Creates a typed intermediate query plan, then compiles to<br>a database-specific operation.                 |
| **Policy and Validation Engine** | Enforces project/user permissions, read-only rules, query<br>limits, and allowed operations.                |
| **Result Verifier**              | Checks result shape and filter semantics; flags<br>incomplete, suspicious, or contradictory outputs.        |
| **Response Renderer**            | Returns text, rows, pagination metadata, KPI values, and<br>chart specifications.                           |
| **Session Manager**              | Stores conversation state and short summaries; isolates<br>sessions by project and user.                    |
| **Audit and Evaluation**         | Records safe operational metadata and measures query<br>quality without logging secrets or unnecessary PII. |

## **8. Universal Database Gateway and Schema Intelligence**

This is the central technical differentiator. It should be implemented as a pipeline of
deterministic discovery and profiling steps, augmented by an LLM only where semantic interpretation
is useful. The system must not ask an LLM to inspect an entire production database.

### **8.1 Automatic database discovery**

A database cannot be safely discovered from an application name alone. The supported and secure
discovery method is to connect using customer-provided credentials or a customer-hosted connector,
then inspect database-native metadata APIs.

1. Connector handshake: identify engine, version, capabilities, schemas/namespaces, authentication
   mode, and supported introspection operations.

2. Enumerate objects: tables, views, columns, data types, nullability, defaults, indexes,
   constraints, keys, comments, and available statistics.

3. Capture declared relationships: foreign keys, references, unique constraints, and documented view
   definitions.

4. Collect safe object metadata: row estimates/counts where inexpensive, approximate sizes,
   last-modified metadata if available, and permissions visible to the connector.

5. Run bounded profiling: sample a limited number of rows or use aggregate queries to estimate null
   rate, distinct count, common values, min/max, patterns, and candidate identifiers.

6. Normalize metadata into a vendor-neutral internal catalog model while preserving original
   engine-specific details.

7. Store a versioned snapshot, discovery timestamp, connector version, and per-object fingerprint.

8. Mark inaccessible objects, unsupported types, failed profiling, and incomplete discovery
   explicitly rather than pretending the catalog is complete.

SQL discovery can use native INFORMATION_SCHEMA/system catalogs and SQLAlchemy dialect inspection
for supported relational engines. SchemaCrawler is a useful optional JVM-based discovery utility for
JDBC-accessible databases, particularly if broad JDBC coverage is required; it should be evaluated
as an adapter/helper rather than adopted as a mandatory runtime dependency. MongoDB discovery uses
database/collection metadata and bounded sampling because documents are flexible and do not provide
a fixed relational schema.

### **8.2 Recommended initial database support**

| **Database family** | **Initial target** | **Discovery/execution approach**    |
| ------------------- | ------------------ | ----------------------------------- |
| **Relational**      | PostgreSQL         | SQLAlchemy dialect + native catalog |

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

|                    |                                                             | introspection; SQLGlot<br>parsing/validation.                                                  |
| ------------------ | ----------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| **Relational**     | MySQL / MariaDB                                             | SQLAlchemy dialect +<br>INFORMATION_SCHEMA; dialect-<br>aware compiler.                        |
|                    |                                                             | SQLAlchemy; useful for local                                                                   |
| **Relational**     | SQLite                                                      | development and tests, not assumed<br>enterprise production.                                   |
| **Document NoSQL** | MongoDB                                                     | PyMongo; sample-based field/type<br>discovery; aggregation pipeline<br>compiler and validator. |
| **Later adapters** | SQL Server, Oracle, DynamoDB,<br>Redis, Elasticsearch, etc. | Add only after connector, security,<br>and evaluation tests are available.                     |

Support is defined by a tested adapter matrix, not by claiming that one library supports all
engines. SQLAlchemy documents built-in dialects for SQLite, PostgreSQL, MySQL/MariaDB, Oracle, and
MS SQL Server, while external dialects have separate support and maintenance status. MongoDB
requires its own adapter.

### **8.3 Understanding relationships without foreign keys**

Relationship inference is probabilistic. The engine should create candidate edges with evidence,
confidence, and status —not silently promote guesses to guaranteed joins.

| **Signal**                                  | **What it detects**                                                                         | **Caveat**                                                                |
| ------------------------------------------- | ------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| **Name similarity**                         | customer_id, customerId,<br>id_customer, user_ref                                           | Names can be misleading or<br>overloaded.                                 |
| **Type compatibility**                      | Integer-to-integer, UUID-to-UUID,<br>string-to-string                                       | Matching types alone are weak<br>evidence.                                |
| **Uniqueness/cardinality**                  | Candidate parent key is mostly<br>unique; child field repeats                               | Sampling can miss rare duplicates.                                        |
| **Value inclusion**                         | Values in child column overlap with<br>candidate parent key values                          | Partial overlap may be valid; shared<br>codes can create false positives. |
| **Null and distribution profile**           | Null ratio, distinct ratio, common-<br>value patterns                                       | Helps classify likely keys but is not<br>proof.                           |
| **Application/schema**<br>**documentation** | ORM models, migration files,<br>comments, API DTOs, dbt metadata if<br>voluntarily supplied | Source-code access is optional and<br>must be explicitly authorized.      |
| **Query/workload evidence**                 | Observed joins or approved query<br>logs, if customer opts in                               | Sensitive logs must be minimized and<br>governed.                         |

Suggested scoring model (configurable, initially heuristic): normalize name similarity, type
compatibility, parent uniqueness, child-to-parent value coverage, and documentation evidence into a
0–1 score. Start with conservative thresholds: high confidence can be shown as a suggested
relationship; medium confidence requires confirmation or corroborating evidence; low confidence is
not used for automatic joins. Exact thresholds must be calibrated on a benchmark dataset.

Every inferred edge stores: source object/field, target object/field, evidence signals, score,
discovery timestamp, schema versions, review status, and whether it is safe for query planning.
Declared foreign keys remain authoritative and are clearly distinguished from inferred edges.

For NoSQL, relationship inference may identify repeated reference fields, embedded-document
structures, and shared identifiers. The system must understand that a MongoDB collection may contain
heterogeneous document shapes; it

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

should retain observed type variants and path-level frequency rather than flattening every document
into one assumed schema.

### **8.4 Understanding columns and values**

Use a layered semantic profiling process:

9. Structural evidence: field name, data type, constraints, comments, parent object, and neighboring
   fields.

10. Statistical profile: null percentage, approximate cardinality, distinct ratio, min/max, length
    distribution, common values, and format patterns.

11. Semantic pattern detection: email, phone-like value, postal code, currency, date/time, status
    code, boolean-like field, identifier, URL, geographic value, etc. These are candidate
    classifications, not facts.

12. Cross-field context: a field named amount near currency_code and order_date is more likely
    financial; a field named status near deleted_at and activated_at may represent lifecycle state.

13. LLM-assisted description: send only metadata and privacy-approved aggregate/sample
    representations to the configured model to propose descriptions and synonyms.

14. Confidence and review: persist evidence, confidence, provenance, and review state. Ask a project
    admin to confirm important definitions such as salary period, status meanings, or
    customer-vs-user semantics.

Sampling must be bounded and configurable. Prefer aggregate profiles over raw samples. Do not send
raw personal, financial, health, credential, or other sensitive values to an LLM by default. Support
table/column deny-lists, masking, sampling limits, and an option to disable value sampling entirely.

### **8.5 Detecting irrelevant or misleading tables**

Do not classify a table as irrelevant solely because its name looks unusual. Use evidence and
query-specific relevance.

- Object type and metadata: temporary, audit, migration, staging, backup, archive, log, cache, or
  system naming patterns.

- Data profile: row count, column count, field entropy/cardinality, null ratios, timestamp ranges,
  and sample patterns.

- Relationship graph: connectivity to core entities, centrality, and whether it is isolated or only
  linked to staging/log objects.

- Semantic coherence: whether fields and values describe a consistent entity or unrelated payload.

- Usage evidence: optionally use approved query telemetry or application-provided metadata to
  identify active versus abandoned objects.

- Business glossary and administrator labels: trusted/core, sensitive, deprecated, staging, ignore,
  or queryable.

- Query-time evidence: rank candidate objects by match to intent, semantic similarity, relationship
  path quality, freshness, and policy eligibility.

The engine should never permanently discard an object automatically. It should label it as core,
supporting, operational, staging-like, unknown, deprecated, or excluded, with confidence and an
administrator override. A misleading table that contains the only relevant data must remain
discoverable.

### **8.6 Schema drift and incremental synchronization**

A full rebuild after every change is unnecessary. Use a metadata fingerprint per object and
incremental reconciliation.

15. Initial full discovery creates snapshot S1 and fingerprints each schema object.

16. On a schedule or manual trigger, re-read lightweight metadata and compare fingerprints.

17. Only changed/new/deleted objects are deeply re-profiled. Unchanged objects retain existing
    profiles.

18. Recompute only affected relationship candidates and semantic descriptions when a referenced
    field or object changes.

19. Update retrieval indexes for changed metadata; retain prior snapshots for audit and rollback.

20. Mark cached query plans as stale when dependent objects change.

21. Run a periodic full reconciliation to detect missed events or metadata inconsistencies.

Fingerprint should include object identity, columns/paths, types, constraints, indexes, and relevant
comments—not customer row contents. For NoSQL, fingerprint observed field paths and type-frequency
summaries over bounded

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

samples, with an explicit confidence/coverage indicator. Drift can be detected through periodic
polling initially; CDC/event-driven metadata updates can be added later.

### **8.7 Selecting relevant schema for each question**

Use a hybrid retrieval pipeline rather than putting the full schema into every prompt.

22. Normalize the question: spelling correction, aliases, entity extraction, date/number/currency
    parsing; preserve the original wording.

23. Resolve project, tenant, user permissions, selected data source, and conversation references.

24. Retrieve candidates using lexical search over names/comments/glossary, exact token matching, and
    optional vector similarity over metadata descriptions.

25. Expand candidates through the relationship graph by a bounded number of hops, preferring
    declared/highconfidence reviewed edges.

26. Score objects using question-to-column relevance, table semantics, relationship path confidence,
    permissions, freshness, and project-specific usage evidence.

27. Construct a compact schema pack containing only selected tables/collections, relevant fields,
    key constraints, relationship evidence, value semantics, and uncertainty notes.

28. Ask a clarification question if two materially different interpretations remain plausible or the
    relationship path is weak.

29. Generate a typed query plan against that compact context. Validate all referenced objects
    against the live/known metadata snapshot before execution.

For the first version, PostgreSQL full-text search plus deterministic ranking is sufficient;
pgvector can be added if semantic retrieval quality justifies it. Embeddings should index
descriptions and glossary text—not replace exact metadata lookup or access-control filtering.

### **8.8 Schema intelligence data model**

| **Entity**             | **Key fields (illustrative)**                                                                      |
| ---------------------- | -------------------------------------------------------------------------------------------------- |
| **Project**            | project_id, name, status, configuration_version                                                    |
| **DataSource**         | source_id, project_id, engine, endpoint_ref,<br>database_name, capabilities, secret_ref            |
| **SchemaSnapshot**     | snapshot_id, source_id, created_at, fingerprint,<br>completeness_status                            |
| **SchemaObject**       | object_id, snapshot_id, namespace, name, object_type,<br>description, classification               |
| **Field**              | field_id, object_id, path, name, data_type, nullable,<br>sensitivity, profile_ref                  |
| **Relationship**       | edge_id, source_field, target_field, edge_type,<br>confidence, evidence, review_status             |
| **SemanticDefinition** | definition_id, object_or_field_id, description, synonyms,<br>business_type, confidence, provenance |
| **Policy**             | policy_id, project_id, user/role scope, allowed<br>objects/fields, row limits, query rules         |
| **SyncState**          | source_id, last_success, cursor/fingerprint, errors,<br>next_sync_at                               |

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

## **9. Query Understanding, Planning, and Execution**

### **9.1 Query pipeline**

User message

-> normalize language / correct likely typos

- -> classify task and extract constraints

- -> resolve entities, metrics, dates, and references

-> retrieve relevant schema + semantic context

- -> check ambiguity and permission

- -> build typed intermediate query plan (IR)

- -> compile to SQL / MongoDB pipeline / adapter operation

- -> parse and validate against dialect + schema + policy

- -> execute read-only with timeout and row/byte limits

- -> verify result constraints and completeness

- -> render answer, table, KPI, or chart spec

### **9.2 Intermediate Representation (IR)**

The LLM should preferably produce a structured, typed query plan rather than unrestricted executable
code. The IR captures intent independently of database syntax. Each adapter compiles only supported
IR operations into its native query language.

{ "source_id": "crm_primary", "operation": "select", "entities": ["employee"], "fields":
["employee.name", "employee.city", "employee.salary"], "filters": [ {"field": "employee.city",
"operator": "eq", "value": "Hyderabad"}, {"field": "employee.salary", "operator": "eq", "value":
15000}, {"field": "employee.name", "operator": "ends_with", "value": "z"} ], "sort": [], "limit":
100, "aggregation": null }

The IR must be validated with Pydantic or equivalent schemas, and must not allow arbitrary
functions, raw fragments, unapproved operators, or unbounded scans. Some advanced queries may
require a controlled SQL AST path; those must still pass parser, policy, and execution checks.

### **9.3 Read-only execution policy**

- Use a dedicated read-only database principal with the minimum required grants.

- Allow only approved read operations; reject DDL, DML, stored procedure calls, multi-statement
  payloads, and unsafe functions by default.

- Use parameterized values; never concatenate user-provided values into SQL strings.

- Enforce schema/table/column allow-lists and row/byte limits.

- Apply statement timeout, connection timeout, and cancellation.

- Use read replicas or customer-approved reporting views when available.

- Enforce tenant filters and row-level access outside model reasoning; prefer database row-level
  security where supported.

- Do not return credentials, internal connection strings, raw stack traces, or hidden schema details
  to end users.

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

### **9.4 Ambiguity and abstention**

The system should ask a question when a missing detail changes the result materially—for example,
“salary” could mean gross monthly or annual salary, “recent” has no agreed time window, or multiple
customer tables are plausible. It should abstain when the requested information is not present,
access is denied, schema evidence is insufficient, or the request is unrelated to connected data and
no safe answer can be grounded.

Confidence must be based on observable evidence (schema match, semantic mapping, relationship
confidence, policy status, query validation, result checks), not a free-form LLM self-rating alone.
The system should explain what is missing without exposing restricted metadata.

## **10. Result Verification and Response Generation**

- Validate that each returned row satisfies requested deterministic filters where feasible.

- Check expected fields, data types, null behavior, duplicate behavior, and aggregate shape.

- Distinguish zero matches from query failure, permission denial, incomplete scan, and truncation.

- Return count and pagination metadata; never imply that a limited sample is the full result.

- Preserve source provenance: data source, query timestamp, schema snapshot, and applied filters.

- Use deterministic calculations for counts, sums, averages, percentages, and chart series whenever
  possible.

- Use the LLM for explanation and natural-language presentation, not as the authority for
  recalculating results.

- Do not infer causation, intent, or unsupported business meaning from correlated fields.

The response contract should be machine-readable: status, answer text, columns, rows, total/returned
counts, pagination token, warnings, provenance, suggested follow-ups, and optional chart
specification. The CRM renders the data; the AI service should not return arbitrary executable HTML
or JavaScript.

### **10.1 Visualization contract**

The model may propose a chart type, but the backend validates that the result has compatible fields.
Example chart types: line, bar, stacked bar, pie/donut (only for a small number of categories), and
KPI card. Return a declarative JSON chart specification with data references; do not generate
executable scripts.

## **11. Integration Wrapper and Developer Experience**

### **11.1 Integration contract**

The product should expose a language-neutral REST API and embeddable JavaScript widget. Optional
client SDKs can be published later for Python, Node.js, Java, and .NET. The SDK is convenience only;
the platform must remain usable without it.

POST /v1/projects/{project_id}/chat Authorization: Bearer <signed-user-token> Content-Type:
application/json { "session_id": "opaque-session-id", "message": "Find customers in Hyderabad",
"locale": "en-IN" }

The signed token must identify the authenticated end user and carry or resolve project/tenant/role
context. Never trust user_id, tenant_id, or role values supplied only in an editable request body.
The platform validates issuer, audience, expiry, signature, and allowed project.

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

### **11.2 Example response**

{ "status": "success", "message": "I found 15 matching customers.", "data": { "columns":
["customer_name", "city", "status"], "rows": [], "returned_count": 15, "total_count": 15,
"has_more": false }, "warnings": [], "suggestions": ["Group these customers by status", "Show
monthly signups"], "visualization": null, "provenance": { "source_id": "crm_primary", "executed_at":
"ISO-8601 timestamp", "schema_snapshot_id": "snapshot-reference" } }

### **11.3 Database registration**

A project administrator registers a data source in an authenticated admin interface or provisioning
API. Credentials are stored in an encrypted secret store or injected from environment/secret
manager; they are never stored in plain text in project metadata, returned by APIs, or included in
prompts/logs. The registration workflow tests connectivity, verifies read-only permissions,
discovers metadata, and presents a review screen for inferred relationships and semantic
definitions.

## **12. Security, Privacy, and Governance**

- Project and tenant isolation on every API, metadata lookup, session, cache key, query plan, and
  result.

- Secrets encryption at rest and TLS in transit; redact credentials from logs and exceptions.

- Read-only least-privilege database users; optional separate credential per tenant/source.

- End-user identity propagation with signed tokens and short expiry.

- Role-based and attribute-based access policies for objects, columns, and rows.

- Sensitive-field classification and masking; default deny for high-risk fields until configured.

- Prompt-injection defense: database content is untrusted data, never system instructions. Ignore
  instructions embedded in rows, comments, and documents.

- Query allow-list, AST validation, parameter binding, timeouts, result limits, and database-side
  permissions.

- Audit logs record who asked, which project/source was used, policy outcome, query fingerprint,
  execution status, row count, and latency. Avoid storing raw sensitive result rows by default.

- Retention controls for conversations, prompts, and audit events; configurable deletion/export.

- LLM data minimization: send only necessary schema context and user question; disclose provider
  processing and retention to the customer.

- Admin controls to exclude schemas/tables/columns from discovery, sampling, retrieval, and query
  execution.

Security must be reviewed against an established application security checklist before production
deployment. The platform is not considered secure merely because it uses prompt instructions or a
read-only prompt template.

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

## **13. Initial Technology Stack (Free/Open-Source First)**

| **Layer**                   | **Initial choice**                                              | **Reason / notes**                                                                                                                                   |
| --------------------------- | --------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
|                             |                                                                 | Fast development, typed APIs, broad                                                                                                                  |
| **Backend/API**             | Python 3.12+ and FastAPI                                        | database ecosystem; any source<br>stack can call HTTP API.                                                                                           |
| **Validation/contracts**    | Pydantic                                                        | Typed request, response, policy, and<br>query-plan models.                                                                                           |
| **Workflow**                | Plain Python state machine initially;<br>LangGraph optional     | Avoid unnecessary framework<br>complexity; adopt graph<br>orchestration if<br>branching/checkpointing warrants it.<br>LangGraph core is open source. |
| **LLM abstraction**         | Small provider adapter interface;<br>LiteLLM optional           | Customer supplies API key; keep<br>model provider replaceable.                                                                                       |
| **Relational connectivity** | SQLAlchemy 2.x + native driver<br>packages                      | Common interface for several SQL<br>engines; dialect support must be<br>verified per engine.                                                         |
| **SQL parsing**             | SQLGlot                                                         | Dialect-aware SQL<br>parsing/transpilation; not a security<br>boundary by itself.                                                                    |
| **MongoDB**                 | PyMongo                                                         | Native MongoDB connection,<br>metadata sampling, and aggregation<br>execution.                                                                       |
| **Metadata/session store**  | PostgreSQL                                                      | Reliable relational metadata store;<br>can also hold sessions and audit<br>metadata.                                                                 |
| **Vector search**           | PostgreSQL full-text search first;<br>pgvector optional         | Keep initial dependencies small; add<br>embeddings only if retrieval<br>evaluation proves useful.                                                    |
| **Background sync**         | In-process scheduled job initially;<br>APScheduler optional     | Enough for a single-instance base<br>system; replaceable by a queue later.                                                                           |
| **Frontend widget**         | Vanilla TypeScript/JavaScript + Web<br>Components               | Framework-neutral embed; works<br>inside React, Angular, Vue, Java-<br>rendered pages, etc.                                                          |
| **Packaging**               | Docker + Docker Compose                                         | Reproducible self-hosted<br>deployment; no paid platform<br>required.                                                                                |
| **Testing**                 | pytest, Testcontainers where<br>supported, contract tests       | Automated adapter and workflow<br>validation.                                                                                                        |
| **Observability**           | Python logging + OpenTelemetry API;<br>Prometheus/Grafana later | Instrument from day one; full<br>telemetry backend can be added<br>when needed.                                                                      |

License and transitive-dependency review is required before adopting each package. “Open source”
does not automatically mean every deployment or use case is free of obligations. Pin versions,
generate an SBOM, and review licenses/security advisories.

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

### **13.1 Why not adopt a large data catalog immediately?**

OpenMetadata and DataHub are powerful open-source metadata platforms and can be evaluated if the
company already operates a broad data estate. For the initial chatbot foundation, they may add
deployment and operational complexity beyond what is needed. Build a compact internal catalog
abstraction first, keeping an export/import path so a mature catalog can be integrated later.
SchemaCrawler is a candidate utility for JDBC-based discovery and schema comparison, not a mandatory
dependency.

### **13.2 LLM model strategy**

The platform must accept a customer-provided key and support multiple providers/models through a
replaceable interface. Do not hard-code one model vendor. Benchmark candidate models on the same
test suite for schema linking, clarification quality, query-plan correctness, refusal behavior,
latency, and token cost. Use deterministic code for introspection, validation, policy enforcement,
profiling, and arithmetic. Use the LLM only for language understanding, semantic proposals,
query-plan drafting, and concise explanation.

No specific model is finalized in this PRD. Selection depends on customer API budget,
data-processing policy, region, tool-calling/structured-output reliability, and benchmark results.

## **14. Free-from-Start Constraint and Deployment Reality**

The requirement is interpreted as: all application code, libraries, database software, local
development tooling, and deployment tooling should be free/open-source; the customer supplies and
pays for its chosen LLM API key. The first deployment should run on company-owned or customer-owned
infrastructure using Docker Compose.

Important limitation: there is no reliable promise of a permanently free production server. Public
cloud free tiers can change, impose quotas, sleep, restrict networking, or prohibit production
workloads. If the company has an existing VM/server, the software stack can be deployed without
purchasing additional software. Otherwise, compute, storage, backup, bandwidth, domain, and power
costs may apply.

| **Need**              | **Free-first approach**                                                 | **Production caveat**                                                |
| --------------------- | ----------------------------------------------------------------------- | -------------------------------------------------------------------- |
| **Development**       | Local Docker Compose on developer<br>machine                            | Local machine is not production<br>hosting.                          |
|                       |                                                                         | Backups, disk, monitoring, and                                       |
| **Platform database** | Self-hosted PostgreSQL                                                  | patching remain operational<br>responsibilities.                     |
| **Cache**             | No Redis in initial release; in-process<br>bounded cache only if needed | Single process only; no shared cache<br>semantics.                   |
| **Background work**   | Scheduled task in same deployment                                       | Missed jobs/restarts must be<br>handled; later move to queue/worker. |
| **Deployment**        | Docker Compose on existing Linux<br>server/VM                           | No autoscaling or high availability in<br>baseline.                  |
| **LLM**               | Customer-provided API key                                               | API usage is not free; enforce budget<br>and token controls.         |
| **Monitoring**        | Structured logs and health endpoints                                    | Prometheus/Grafana/central logging<br>can be added later.            |

The initial architecture must not depend on a free hosted database, free vector service, paid
observability SaaS, paid orchestration service, or paid managed cache.

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

## **15. Base Release vs Future Upgrades**

| **Capability**       | **Base release (required)**                          | **Later upgrade path**                                              |
| -------------------- | ---------------------------------------------------- | ------------------------------------------------------------------- |
| **Deployment**       | Single-instance Docker Compose                       | Kubernetes / multiple replicas / blue-<br>green                     |
| **Caching**          | No Redis dependency; optional<br>bounded local cache | Redis shared cache, invalidation,<br>distributed rate limits        |
| **Background tasks** | In-process scheduler and retry state                 | Celery/RQ/Arq + broker or durable job<br>system                     |
| **Database access**  | Direct connection adapters                           | Outbound in-network connector/data<br>plane                         |
| **Database support** | PostgreSQL, MySQL, SQLite,<br>MongoDB                | SQL Server, Oracle, DynamoDB,<br>Elasticsearch, additional engines  |
| **Schema sync**      | Manual + periodic incremental sync                   | CDC/events, connector fleet,<br>scheduled orchestration             |
| **Sessions**         | PostgreSQL-backed session state                      | Redis hot state + durable PostgreSQL<br>history                     |
| **LLM routing**      | Configurable provider/model adapter                  | Cost-aware routing, fallbacks, per-<br>tenant budgets               |
| **Retrieval**        | Lexical + graph ranking; optional<br>pgvector        | Hybrid search, reranking, catalog<br>integration                    |
| **Observability**    | Structured logs, health checks,<br>request IDs       | OpenTelemetry collector,<br>Prometheus, Grafana, tracing<br>backend |
| **Scale**            | Single instance, bounded<br>concurrency              | Horizontal workers, queue,<br>connection pool governance            |

Future-ready means interfaces, contracts, and data models are designed now—not that every advanced
component is installed now. Avoid premature microservices and distributed infrastructure.

## **16. Functional Requirements**

| **ID**    | **Requirement**          | **Description**                                                                                |
| --------- | ------------------------ | ---------------------------------------------------------------------------------------------- |
| **FR-01** | Project registration     | Admin can create, update, disable,<br>and inspect a project.                                   |
| **FR-02** | Data source registration | Admin can register one or more<br>supported data sources per project.                          |
| **FR-03** | Connectivity validation  | System tests connectivity and checks<br>read-only access before activation.                    |
| **FR-04** | Schema discovery         | System discovers supported objects<br>and metadata automatically.                              |
|           |                          | System stores snapshots and<br>i                                                               |
| **FR-05** | Schema versioning        | fingerprints for schema change<br>detection.                                                   |
| **FR-06** | Relationship inference   | System proposes non-declared<br>relationships with evidence,<br>confidence, and review status. |
| **FR-07** | Semanticprofiling        | Systemprofiles fields andproposes                                                              |

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

|           |                           | semantic descriptions without<br>unrestricted raw-data transfer.                          |
| --------- | ------------------------- | ----------------------------------------------------------------------------------------- |
| **FR-08** | Object classification     | System labels objects as<br>core/supporting/staging-like/unknow<br>n/deprecated/excluded. |
| **FR-09** | Relevant schema retrieval | System selects compact, permission-<br>filtered context for each question.                |
| **FR-10** | Natural-language query    | System translates supported user<br>requests into typed query plans.                      |
| **FR-11** | Clarification             | System asks a targeted question<br>when ambiguity materially affects<br>results.          |
| **FR-12** | Safe execution            | System executes only authorized,<br>read-only, validated operations.                      |
| **FR-13** | Result verification       | System checks output against filters<br>and reports limits/errors.                        |
| **FR-14** | Structured response       | System returns text, rows, counts,<br>warnings, provenance, and<br>pagination.            |
| **FR-15** | Visualization             | System returns validated chart/KPI<br>specifications where suitable.                      |
| **FR-16** | Conversation sessions     | System supports isolated sessions<br>and context carry-over.                              |
| **FR-17** | Auditability              | System records query and policy<br>events without unnecessary sensitive<br>payloads.      |
| **FR-18** | Integration               | Any stack can integrate through REST<br>and embeddable JavaScript widget.                 |
| **FR-19** | Schema sync               | System performs incremental<br>metadata synchronization.                                  |
|           |                           | Admin can approve, edit, or reject                                                        |
| **FR-20** | Admin review              | inferred relationships and semantic<br>definitions.                                       |

## **17. Non-Functional Requirements**

| **Area**        | **Baseline requirement**                                                                                 |
| --------------- | -------------------------------------------------------------------------------------------------------- |
| **Security**    | Least privilege, tenant isolation, signed identity context,<br>secret protection, read-only access.      |
| **Correctness** | Never execute a query referencing unknown or<br>unauthorized objects; fail closed.                       |
| **Reliability** | Clear error states; bounded retries only for transient<br>failures; no duplicate execution side effects. |
| **Performance** | Set configurable request, query, and LLM timeouts;<br>capture latency at each stage.                     |
| **Cost**        | Token budgets, compact schema context, bounded<br>sampling, deterministic processing wherever possible.  |

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

| **Maintainability** | Adapter interfaces, typed contracts, modular package<br>boundaries, tests, versioned migrations.                                     |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| **Portability**     | Dockerized self-host deployment; no dependency on a<br>specific source application framework.                                        |
| **Privacy**         | Minimize raw data exposure to LLM; configurable<br>masking, exclusions, retention.                                                   |
| **Extensibility**   | New database adapter, model provider, auth provider,<br>and visualization type can be added without rewriting core<br>orchestration. |
| **Explainability**  | Expose query filters, source, timestamp, warnings, and<br>confidence evidence at appropriate user/admin levels.                      |

## **18. Acceptance Criteria and Evaluation**

A release is not accepted based only on a successful demo. Build a repeatable evaluation dataset
with representative schemas, natural-language questions, expected query plans/results, ambiguity
cases, permission cases, and schema drift changes.

| **Metric**                           | **Initial target / gate**                                                                                                                 |
| ------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------- |
| **Supported adapter contract tests** | All mandatory tests pass for each declared supported<br>database/version.                                                                 |
| **Schema discovery completeness**    | At least 95% of supported metadata fields discovered on<br>benchmark fixtures; report unsupported metadata<br>explicitly.                 |
| **Relationship inference**           | Precision prioritized over recall; no inferred edge may be<br>treated as a declared FK. Set numeric targets after<br>benchmark labelling. |
| **Schema retrieval**                 | Relevant tables/fields appear in top-k on benchmark<br>questions; establish measured baseline before release.                             |
| **Query-plan correctness**           | Measure exact filter, join, aggregation, and limit<br>correctness on a held-out benchmark.                                                |
| **Unsafe operation rejection**       | 100% of test cases for DML/DDL, multi-statement,<br>unauthorized object, and tenant-bypass attempts<br>rejected.                          |
| **Clarification quality**            | Ambiguous benchmark prompts should trigger a<br>clarification rather than silently guessing.                                              |
| **Result verification**              | Known filter/aggregation violations detected in automated<br>test fixtures.                                                               |
| **Schema drift**                     | Added/renamed/dropped field detected on next<br>configured sync; only affected metadata is reprocessed.                                   |
| **Tenant isolation**                 | Cross-project and cross-user access tests pass with zero<br>leakage.                                                                      |
| **Cost**                             | Record prompt/completion tokens and cost per<br>successful question for every model benchmark.                                            |

Numeric accuracy targets for semantic inference should not be invented before labelled evaluation
data exists. Start with a conservative policy: false joins and unauthorized access are more costly
than asking for clarification.

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

## **19. Testing Strategy**

- Unit tests: metadata normalization, fingerprints, scoring, policy evaluation, IR validation,
  compiler, result checks.

- Connector contract tests: connectivity, introspection, read-only enforcement, timeout, pagination,
  error normalization.

- Integration tests: real disposable PostgreSQL/MySQL/MongoDB instances where feasible.

- Golden NL-to-query tests: fixed schemas, prompts, expected plans, and expected result sets.

- Adversarial tests: prompt injection in table comments and row values, malicious identifiers, SQL
  injection, oversized queries, cross-tenant requests.

- Drift tests: add, rename, drop, type-change, index-change, and collection-shape-change scenarios.

- Privacy tests: confirm excluded columns and raw samples never reach LLM prompts or logs.

- Load tests later: concurrency, connection pool saturation, long-running queries, and model rate
  limits.

## **20. Delivery Roadmap**

| **Phase**                       | **Deliverables**                                                                         | **Exit condition**                                                         |
| ------------------------------- | ---------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| **0. Discovery & design**       | Supported DB matrix, threat model,<br>data model, API contract, benchmark<br>fixtures    | Architecture and scope approved.                                           |
| **1. Platform foundation**      | FastAPI app, PostgreSQL metadata<br>store, project registry, auth, Docker<br>Compose     | Project and data source can be<br>registered securely.                     |
| **2. Database gateway**         | PostgreSQL/MySQL/SQLite adapters,<br>MongoDB adapter, read-only<br>execution             | Connectivity, introspection, and<br>adapter contract tests pass.           |
| **3. Schema intelligence**      | Snapshots, profiling, inferred edges,<br>semantic metadata, drift sync                   | Schema catalogue is useful and<br>changes are detected.                    |
| **4. Query intelligence**       | Question normalization, schema<br>retrieval, IR, dialect compilers, policy<br>validation | Benchmark questions compile and<br>execute safely.                         |
| **5. Conversation and results** | Sessions, clarification, result<br>verification, response contract,<br>follow-ups        | End-to-end chat flow works for<br>supported cases.                         |
| **6. CRM integration**          | Embeddable widget, REST docs,<br>token forwarding, admin setup                           | At least one non-Python application<br>integrates without backend rewrite. |
| **7. Hardening**                | Security tests, privacy controls, audit,<br>evaluation, deployment guide                 | Release gates pass in staging.                                             |
| **8. Upgrade path**             | Redis, workers, richer observability,<br>connector agent, more DBs                       | Only added when scale/customer<br>needs justify them.                      |

## **21. Risks and Mitigations**

| **Risk**                         | **Impact**                         | **Mitigation**                         |
| -------------------------------- | ---------------------------------- | -------------------------------------- |
|                                  |                                    | Confidence/evidence, conservative<br>l |
| **False relationship inference** | Wrong joins and misleading answers | thresholds, review workflow,           |
|                                  |                                    | benchmark precision.                   |
| **Ambiguous business meaning**   | Technically valid but incorrect    | Glossary, admin definitions,           |

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

|                                                  | interpretation                                  | clarification, provenance.                                                                   |
| ------------------------------------------------ | ----------------------------------------------- | -------------------------------------------------------------------------------------------- |
| **Schema drift**                                 | Stale context and failed queries                | Fingerprints, incremental sync, live<br>validation, snapshot versioning.                     |
| **NoSQL heterogeneity**                          | Incorrect assumptions about<br>document shape   | Path-level profiles, observed type<br>distributions, engine-specific<br>compiler.            |
| **Sensitive data sent to LLM**                   | Privacy/compliance breach                       | Data minimization, masking,<br>sampling controls, opt-outs,<br>customer key/provider review. |
| **Tenant leakage**                               | Severe security incident                        | Tenant scoping at every layer,<br>database credentials isolation,<br>adversarial tests.      |
| **LLM hallucination or prompt**<br>**injection** | Unsafe or unsupported query                     | Typed IR, deterministic policy gate,<br>treat data as untrusted, abstain.                    |
| **Free-hosting assumptions**                     | Unavailable or unreliable production<br>service | Use customer-owned infrastructure;<br>document unavoidable<br>infrastructure/API costs.      |
|                                                  |                                                 | Modular monolith; defer Redis,                                                               |
| **Overengineering early**                        | Slow delivery and operational burden            | Kubernetes, queues, and<br>microservices.                                                    |
| **Database engine diversity**                    | Large maintenance burden                        | Explicit support matrix, adapter<br>certification, staged rollout.                           |

## **22. Open Decisions to Finalize During Technical Design**

- Which database engines are mandatory for the first customer pilot: PostgreSQL, MySQL, MongoDB,
  and/or SQL Server?

- Will the first pilot use direct connectivity only, or is an outbound-only in-network connector a
  launch requirement?

- How will the enterprise authenticate CRM users: OIDC/JWT from the CRM, a shared identity provider,
  or a platformmanaged identity?

- Which user roles and row/column restrictions must be represented in the initial authorization
  model?

- Will admins manually approve inferred relationships before the AI can use them, or can
  high-confidence edges be used with explicit warning?

- What data profiling policy is acceptable: aggregate-only, masked samples, or no sample values?

- Which LLM provider/model is permitted by the company's data-processing and budget policies?

- Where will the first instance be deployed, and what existing server resources are available?

- Which business-critical question set can be used as the initial accuracy benchmark?

## **23. Recommended Initial Architecture Decisions**

| **Decision**                        | **Recommendation**                                                                |
| ----------------------------------- | --------------------------------------------------------------------------------- |
| **Architecture style**              | Modular monolith, clean adapter boundaries, one<br>deployable API service.        |
| **Application-stack compatibility** | REST API + embeddable Web Component; optional SDKs<br>later.                      |
| **Database access**                 | Direct read-only connection first; connector agent as a<br>supported future mode. |

Confidential working document • Version 1.0 • 18 December 2026

||**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**| |---|---|
|**Initial databases**|PostgreSQL, MySQL, SQLite for development/testing,<br>MongoDB.| |**Schema
source of truth**|Live database introspection + versioned metadata<br>snapshots.| |**Relationship
inference**|Heuristic/statistical candidate scoring with evidence and<br>review status.| |**Semantic
understanding**|Metadata + bounded profiles + optional LLM proposals +<br>human-approved glossary.|
|**Schema retrieval**|Lexical retrieval + relationship graph expansion + ranking;<br>vector search
optional.| |**Query generation**|Typed intermediate representation compiled by database-<br>specific
adapters.| |**Execution safety**|Read-only database identity + deterministic policy and<br>AST
checks.| |**Deployment**|Docker Compose on company/customer-owned<br>infrastructure.| |**Scale
upgrades**|Redis, worker queue, distributed tracing backend,<br>connector fleet, Kubernetes later.|

## **24. Reference Technologies and Research Links**

The following are candidate technologies and reference documentation. They are not blanket
endorsements; versions, licenses, security posture, connector coverage, and maintenance activity
must be checked at implementation time.

- **FastAPI —** Python API framework. https://fastapi.tiangolo.com/

- **SQLAlchemy supported platforms —** Relational dialect coverage and integration model.
  https://www.sqlalchemy.org/features.html

- **SQLGlot —** SQL parsing, AST inspection, and dialect transpilation. https://sqlglot.com/

- **SchemaCrawler —** JDBC-based database schema discovery, diagrams, and schema comparison.
  https://www.schemacrawler.com/index.html

- **PyMongo —** MongoDB Python driver. https://pymongo.readthedocs.io/

- **pgvector —** Optional vector similarity search inside PostgreSQL.
  https://github.com/pgvector/pgvector

- **LangGraph —** Optional open-source workflow orchestration; core library can be self-hosted.
  https://www.langchain.com/langgraph

- **OpenMetadata —** Potential future metadata catalog integration.
  https://github.com/open-metadata/OpenMetadata

- **DataHub ingestion —** Potential future metadata ingestion/catalog integration.
  https://github.com/datahub-project/datahub

- **OpenTelemetry —** Vendor-neutral instrumentation for traces, metrics, and logs.
  https://opentelemetry.io/docs/

- **Docker Compose —** Local and single-host multi-container deployment.
  https://docs.docker.com/compose/

## **25. Final Product Definition**

Universal Database Intelligence System (UDIS) is a self-hostable, database-agnostic conversational
data intelligence platform that integrates with enterprise applications of any technology stack
through a language-neutral API and embeddable interface. It discovers and versions database
metadata, profiles data safely, infers relationships with evidence and confidence, builds
projectspecific semantic context, retrieves only relevant schema for each question, compiles
natural-language intent into validated database operations, enforces deterministic security
policies, verifies results, and returns structured answers and visualizations.

Confidential working document • Version 1.0 • 18 December 2026

**UNIVERSAL DATABASE INTELLIGENCE SYSTEM (UDIS) | PRODUCT REQUIREMENTS DOCUMENT**

The first release prioritizes correctness, security, portability, and a clean upgrade path over
premature scale. It uses free/open-source software and customer-provided LLM credentials, deploys on
existing infrastructure through Docker Compose, and deliberately defers Redis caching, distributed
workers, Kubernetes, and horizontal scaling until actual usage requires them.

The defining product promise is not “the AI can query any database automatically.” It is: “For every
explicitly supported and securely connected data source, UDIS builds a transparent, evidence-backed
understanding of its structure and meaning, answers only within the user's permissions and available
data, and asks rather than guesses when confidence is insufficient.”

Confidential working document • Version 1.0 • 18 December 2026
