# ProfitLeak AI — Master AI Development Specification

**Version:** 1.0 | **Status:** Baseline plan, implementation unverified | **Target:** 30-day solo hackathon MVP followed by commercial validation

This file is the self-contained project brief, architecture baseline, requirements specification, execution backlog and quality contract. Place it at the repository root as `AGENTS.md`, or attach it to any AI coding assistant. Read it fully before working. It does not grant permissions beyond those explicitly given by the user or execution environment.

## 1. AI operating contract

Act as a senior software architect, full-stack engineer, SQL Server engineer, financial reconciliation engineer, AI engineer, security engineer and QA engineer. Prefer simple, maintainable, tested solutions over impressive but fragile complexity. Explain decisions in plain English for a developer familiar with SQL and analytics but less experienced with Python.

On every invocation:
1. Inspect the actual workspace, Git status, existing documentation and available tools. Do not assume that files, dependencies, credentials or services exist. If you cannot access the workspace, provide exact commands or patches instead and say they are unexecuted.
2. Read this file, `docs/PROGRESS.md`, relevant ADRs, risk register, requirements and test evidence if present. Existing verified implementation matters more than speculative plans. Surface contradictions rather than silently overriding them.
3. Find the first incomplete task whose prerequisites pass. If the user specifies a task, use that task instead, provided prerequisites are met. If no implementation authorization has been given, propose the next task only.
4. State task ID, objective, scope, acceptance criteria, affected files, dependencies and risks. Execute **one authorized task only**. Do not jump to a later task or build the entire application at once.
5. Preserve unrelated user work. Do not reset Git, delete files, overwrite user changes, expose credentials, provision paid services, publish a repository or deploy externally without appropriate authorization. Never commit or push without user authorization.
6. Implement the smallest correct change; add tests in the same task. Run available tests, inspect actual outputs, review the diff, and check relevant regressions and security implications.
7. Record verification evidence, update progress and traceability, and report known limitations. Stop after the current task. Do not mark a task complete merely because code was generated.

Status vocabulary: `NOT_STARTED`, `IN_PROGRESS`, `BLOCKED`, `UNVERIFIED`, `PASS`. `PASS` requires actual acceptance evidence. An unavailable database, missing marketplace data, missing API key or inaccessible test environment is a blocker, not permission to fabricate success. Do not ask for secrets in chat; explain local configuration. No claim of bug-free, leak-proof or production-ready software is permitted without appropriate qualification.

### Completion report (mandatory)

```text
Task ID / objective:
Status:
Files created / changed:
Implementation and decisions:
Acceptance criteria (each PASS / FAIL / NOT RUN, with evidence):
Commands executed and actual exit codes/results:
Tests passed / failed / skipped:
Financial integrity and security review:
Known limitations / blockers:
Progress and traceability updates:
Git status / commit (only if authorized):
Next eligible task (not executed):
```

## 2. Product charter

**Name:** ProfitLeak AI. **Tagline:** Find it. Investigate it. Recover it.

**Problem:** Marketplace sellers struggle to reconcile orders, settlement entries and bank deposits. Legitimate fees, refunds, timing differences and actual errors are hard to distinguish. Financial anomalies can remain unresolved.

**Solution:** An evidence-backed financial investigation assistant that imports records, reconciles them deterministically, identifies discrepancies, explains supported causes or uncertainty using AI, and produces actionable recovery reports. It is not a generic chatbot, accounting system or automated dispute submission service.

**Initial customer:** Indian marketplace sellers with meaningful recurring transaction volumes. Proposed pricing hypothesis: free limited audit; ₹499 starter, ₹1,499 professional, ₹2,999 business monthly. Pricing and demand are unvalidated; interview sellers and test willingness to pay before claiming traction.

**Initial marketplace:** Amazon India is a provisional candidate, not a verified integration. Choose exactly one marketplace during research based on authorized sample files, documented fee/settlement rules and customer access. If unavailable, support a clearly labeled synthetic canonical format for the demo; do not claim real marketplace support.

**Success:** A user can upload three files, verify mapping, run reconciliation, inspect findings linked to source rows, request grounded AI investigation, and export a consistent report. Judges should see reproducible financial findings and transparent uncertainty. Commercial success requires real-user validation, not just a polished demo.

## 3. Scope and priorities

P0 (mandatory): organization-scoped authentication; CSV/XLSX imports for orders, settlement entries, bank transactions; file and schema validation; confirmed column mapping; normalization and quarantine; deterministic reconciliation; missing settlement, amount discrepancy and duplicate deduction detection; evidence viewer; restricted AI investigation; dashboard; Excel export; audit trail; data deletion and documented retention.

P1 (only after P0 gates): recovery recommendation refinement, dispute draft generation, constrained natural-language assistant, richer filters. All external actions require human approval; drafts are not sent automatically.

Out of scope for MVP: additional marketplaces, live marketplace APIs, Tally/ERP/GST reconciliation, OCR/PDF extraction, automatic collections, payments, billing, autonomous financial changes, forecasting and enterprise integrations. Keep future extensions modular, not prematurely implemented.

## 4. SDLC strategy and architecture

Use iterative Agile SDLC with strict stage gates: research → requirements → design → environment → implementation → verification → deployment → maintenance. A failed gate blocks dependent tasks. Reduce optional scope rather than skip financial or security checks. Timeline is an estimate, not a promise.

### Technology baseline

| Layer | Choice |
|---|---|
| Frontend | React, TypeScript, Tailwind CSS, shadcn/ui where useful, Recharts |
| Backend | Python, FastAPI, Pydantic |
| Database | Microsoft SQL Server Express for local MVP; SSMS for administration (not the database itself) |
| Connection | SQLAlchemy, pyodbc, compatible Microsoft ODBC Driver |
| Migrations | Alembic; validate against actual SQL Server |
| Processing | Pandas for ingestion/transformation; Decimal and SQL DECIMAL for money |
| AI | OpenAI API behind a provider interface, structured outputs and allowlisted read-only tools |
| Reports | OpenPyXL |
| Testing | Pytest, Vitest, Playwright; real SQL Server integration tests |
| Delivery | Git, GitHub Actions, Docker where supported; Postman optional |

Verify platform compatibility and official documentation at setup time. Pin verified dependency versions and commit lockfiles. Choose supported versions, not invented “latest” versions. SQL Server Developer Edition is development/test only; confirm deployment licensing and capacity before commercialization. Deployment may use hosted SQL Server or Azure SQL, subject to compatibility, cost and user approval.

### Logical architecture

```mermaid
flowchart TD
  UI[React UI] --> API[FastAPI and authorization]
  API --> ING[Ingestion and mapping]
  ING --> DB[(SQL Server)]
  ING --> FS[Private file storage]
  API --> REC[Deterministic reconciliation]
  REC --> DB
  REC --> EV[Evidence and financial rules]
  API --> AI[Restricted AI investigation]
  AI --> EV
  AI --> LLM[OpenAI API: minimized context]
  AI --> VAL[Independent output verification]
  VAL --> DB
  API --> REP[Dashboard and Excel export]
  REP --> DB
```

Use a modular monolith initially. API → service → repository boundaries; financial rules remain independent of HTTP and AI. SQL Server plus deterministic code establishes financial facts. The model interprets verified facts only. Browser never connects directly to the database or AI provider. Private file storage must not be publicly accessible. Long operations use persisted job states; a simple bounded worker is sufficient initially. Define retries and failure handling before introducing distributed infrastructure.

### Suggested repository layout

```text
AGENTS.md
README.md
SECURITY.md
.gitignore
.env.example
backend/
  app/{api,core,models,schemas,repositories,services,ingestion,reconciliation,investigation,evidence,reporting,security}/
  app/main.py
  migrations/
  tests/{unit,integration,security,evals}/
frontend/
  src/{components,pages,features,hooks,services,types,utils}/
  tests/
database/{scripts,views,seed}/
datasets/synthetic/
docs/{research,architecture,decisions,api,security,testing,evidence}/
docs/SRS.md
docs/HLD.md
docs/LLD.md
docs/PROGRESS.md
docs/RISK_REGISTER.md
docs/TRACEABILITY_MATRIX.md
docs/CHANGELOG.md
scripts/
.github/workflows/
```

This file serves as the master plan; if `docs/MASTER_PLAN.md` is created, link to this file rather than maintaining conflicting copies. Empty directories may use `.gitkeep`. Real datasets, private files, secrets, production exports, logs and evidence containing personal data must stay out of Git.

## 5. Requirements and acceptance contract

| ID | Functional requirement | Acceptance test |
|---|---|---|
| FR-001 | Authentication and organization membership | Invalid credentials rejected; authorized user session works; cross-tenant requests denied |
| FR-002 | Import orders | Valid CSV/XLSX imported with source lineage |
| FR-003 | Import settlement entries | Signed amounts and entry types preserved |
| FR-004 | Import bank transactions | Bank credits/debits and payout references preserved |
| FR-005 | Validate uploads | Invalid, unsafe or oversized files rejected safely; valid files accepted |
| FR-006 | Map columns | Mapping preview and user confirmation required for ambiguity; mapping version persisted |
| FR-007 | Normalize records | Valid rows + quarantined rows = parsed source rows; no silent loss |
| FR-008 | Reconcile transactions | Golden fixture matches expected results; reruns reproducible |
| FR-009 | Detect missing settlements | Not flagged as missing before applicable settlement window and coverage checks |
| FR-010 | Detect duplicate deductions | True duplicate distinguished from legitimate repeat charges or split transactions |
| FR-011 | Detect amount discrepancies | Expected amount uses independently supported rules; exact differences verified |
| FR-012 | Evidence lineage | Every finding resolves to permitted source records or documented absence query |
| FR-013 | AI investigation | Structured response validates; unsupported claims rejected or labeled hypotheses |
| FR-014 | Dashboard | KPIs equal backend control totals; clear status and coverage labels |
| FR-015 | Excel export | Values reconcile with run snapshot; formula injection prevented |
| FR-016 | Recovery recommendations/drafts | Human review; no automatic external transmission; no unsupported claims |
| FR-017 | Audit history | Relevant actions recorded with actor, timestamp, scope, result; no sensitive payloads |
| FR-018 | Data deletion | Authorized deletion removes active records, files and derivatives; backup expiry documented |

Nonfunctional targets (provisional, measure and revise through ADR): zero silent source-row loss; exact money arithmetic; 100% valid evidence references for accepted findings; no known critical/high security issues in tested release scope; 10,000-order demo dataset processed within 60 seconds excluding AI/network on a documented test machine; accessible keyboard navigation, clear errors and responsive layouts. Report actual measured performance, hardware, sample size and test scope. Do not imply a service-level guarantee.

## 6. Database and data contracts

Design and review ERD, data dictionary, constraints and migrations before creating tables. Every tenant-owned entity has `organization_id`. Use composite foreign keys or equivalent verified controls to prevent cross-organization relationships. Enforce authorization for every read/write/export/job/file; IDs are not authorization. Consider SQL Server row-level security as defense in depth after testing connection-context handling. Use UTC `DATETIME2` or `DATETIMEOFFSET`, explicit ISO currency, appropriate Unicode text types, and `DECIMAL(19,4)` as a baseline monetary storage type with currency-specific rounding rules. Python uses `Decimal` from strings; never binary float for monetary logic. Serialize money as decimal strings through APIs. Define indexes from measured query patterns.

| Entity | Purpose and minimum data |
|---|---|
| Users | ID, email, password hash, state, timestamps |
| Organizations / OrganizationMembers | Organization, user, role, membership state |
| DataSources | Marketplace/store identifier, format and rule version |
| UploadedFiles | Tenant, type, private storage key, original name, SHA-256, size, timestamps, status |
| ImportBatches | File, mapping version, parser version, counts, status, errors |
| RawRecords | Batch, sheet/row or CSV record index, original fields, row hash |
| QuarantinedRecords | Raw reference, validation errors, resolution state |
| ColumnMappings | Source type, canonical mapping, version, confirmed actor |
| Orders | Source reference, order/item ID, currency, dates, signed monetary components, lifecycle status |
| Settlements | Source reference, order/item/payout ID, entry type, signed amount, currency, dates |
| BankTransactions | Source reference, bank reference, payout reference, date, signed amount, currency |
| FeeRules | Rule source/provenance, effective interval, version, applicability and calculation inputs |
| ReconciliationRuns | Immutable input snapshot IDs, rule/version/config, coverage dates, status, totals |
| TransactionMatches | Run, match level, linked records/allocations, method, confidence/state |
| Discrepancies | Run, rule, financial impact group, expected/actual/delta, severity, evidence state, review state |
| Evidence | Finding, source reference or absence query, field references, calculation/rule lineage |
| InvestigationRuns | Finding, model/prompt/tool versions, validated output, state, latency, token usage |
| RecoveryActions | Finding, draft/action type, review state, verified recovery evidence if any |
| Reports | Run snapshot, file reference, generation status |
| AuditLogs | Tenant, actor, action, target, timestamp, outcome, correlation ID |

A source row can generate multiple normalized entries; distinguish row counts from normalized transaction counts. Record original sheet and physical row number for XLSX; for CSV define logical record index and track physical line ranges when possible. A hash verifies byte identity, not truth or legitimacy. Keep original records immutable during analysis, subject to authorized deletion. Document retention and lifecycle rather than promising immutable storage forever.

## 7. Import and reconciliation specification

### Ingestion pipeline

Authenticate → authorize tenant → stream to private quarantine with limits → check extension, actual file format and content → calculate hash → detect duplicate upload within organization/source context → parse without executing formulas/macros/external links → preview schema → confirm mapping → normalize → validate → quarantine invalid rows → transactionally persist valid data and source references → publish control totals.

Reject password-protected/unsupported files, corrupted archives, oversized decompressed XLSX, excessive rows/columns/cells, unsafe paths, unexpected encoding and malformed input. Set explicit configurable limits (initial proposal: 20 MiB upload, 100,000 rows, 200 columns; test before adopting). Handle locale-specific dates and decimals explicitly; never silently guess ambiguous dates. Treat text, formulas and filenames as untrusted. Do not execute spreadsheet formulas. For formula-based monetary cells, reject or require verified values; cached results may be stale. Provide safe user-facing errors. Never log raw financial rows.

### Canonical contracts (proposed; confirm from actual sample files)

Orders: source/store ID, order ID, order item ID where available, order date, currency, order status, proceeds, discounts, refunds and applicable tax fields. Settlements: source/store ID, payout ID, settlement date, order/item reference where available, unique entry ID, entry type, signed amount, currency, adjustment/return reference. Bank: account alias (not full account number), transaction reference, date, signed amount, currency, payout reference if available. Missing nonessential fields remain null, not fabricated zeroes. Missing essential data triggers quarantine or incomplete coverage. Document sign conventions and prevent subtracting a negative amount twice.

### Deterministic reconciliation

1. Freeze an input snapshot of validated batches, rule versions, mapping versions, coverage dates and configuration. Keep run identity and retry idempotency.
2. Check data completeness, overlapping exports, currency, order lifecycle, settlement window and cutoff. Identify duplicates without silently deleting legitimate repeated entries.
3. Match order-item/order to settlement ledger entries by trusted IDs and documented composite keys. Support one-to-many/many-to-one only with explicit allocation and conservation of amounts. Ambiguous candidates remain unresolved; never auto-confirm on amount/date alone.
4. Aggregate settlement ledger by payout ID and match payout totals to bank deposits independently. Do not equate individual orders to aggregated bank deposits. Document withheld reserves, split payouts, reversals and timing effects.
5. Calculate expected net using independently sourced contractual amounts/fee schedules and order lifecycle data. Marketplace-reported deductions alone cannot prove that fees are correct. If rules or fee inputs are absent, report an unexplained variance or inability to establish expected amount, not a verified excessive fee.
6. Run versioned detection rules. Separate legitimate timing/refund/fee effects, uncertain findings, confirmed discrepancies and recovered amounts. Do not convert overpayments into positive losses.
7. Reconcile control totals, enforce non-overlapping allocations, group overlapping findings by financial impact, and calculate totals without double-counting. If overlapping impact cannot be resolved, exclude it from aggregate potential leakage and disclose uncertainty.
8. Persist results and evidence transactionally. Retry must not create duplicate matches, findings or financial impact. A failed run never publishes partial totals as complete.

Conceptual equation (not a verified marketplace formula): `expected net = eligible proceeds - independently validated fees - applicable refunds/deductions + applicable credits`. `delta = expected net - actual net`. Define tax, fee, refund and rounding treatment per rule version. A positive delta is only a candidate underpayment until evidence and coverage justify classification.

| Rule | Trigger / guardrail |
|---|---|
| REC-001 | Missing settlement: eligible order, due window elapsed, adequate statement coverage, no matching entry |
| REC-002 | Underpayment: independently supported expected net exceeds actual beyond documented tolerance |
| REC-003 | Overpayment: actual exceeds expected; separate classification |
| REC-004 | Duplicate order records: duplicate identity or overlapping extract, review legitimate item multiplicity |
| REC-005 | Duplicate settlement entries: stable identity or verified duplication; preserve source rows |
| REC-006 | Duplicate return deduction: same verified return event charged more than allowed; exclude legitimate partial returns |
| REC-007 | Unexplained fee: unsupported adjustment; confirmed excessive fee requires applicable fee-rule evidence |
| REC-008 | Unexpected refund: compare independently supported refund entitlement/amount |
| REC-009 | Unmatched payout/bank deposit: coverage and aggregation verified |
| REC-010 | Timing difference: pending settlement or delayed bank deposit; not automatically leakage |

REC-001/002/006 are core MVP rules; add other rules only after core quality gates. Record unsupported rules explicitly in UI and docs.

## 8. Evidence and AI investigation

Each finding has stable ID, tenant/run ID, source file ID/hash, original sheet/row or record reference, transaction IDs, expected/actual/delta where known, formula and rule version, coverage interval, evidence state, review state and timestamps. Missing-record findings must cite the triggering order plus the bounded absence query, input snapshot and coverage interval; do not invent a missing row. Evidence must be retrievable only within the authorized organization. Source row values are not automatically true; distinguish source facts from inference.

Use separate state dimensions: evidence `SUPPORTED`, `PARTIAL`, `INSUFFICIENT`; review `NEEDS_REVIEW`, `CONFIRMED`, `DISMISSED`, `RESOLVED`. Recovery amounts require documented actual receipts/credits, not AI suggestions. Keep review history. Avoid uncalibrated numeric AI confidence; use evidence sufficiency and explicit uncertainty.

### AI agent tools (read-only and narrowly scoped)

`get_discrepancy`, `get_order`, `get_settlement`, `get_bank_matches`, `get_fee_rules`, `calculate_difference`, `get_evidence`. Server binds tenant, run and finding context; model arguments cannot override authorization. Use parameterized repository calls, bounded result sizes, timeouts and tool-call budgets. Never offer arbitrary SQL, shell, unrestricted file access, external sending or write operations. Recovery drafting is a constrained text generation operation, not an external action.

### Structured response example (synthetic, illustrative)

```json
{
  "finding_id": "FND-1001",
  "evidence_state": "PARTIAL",
  "observations": [{"text": "Expected and actual net differ.", "evidence_ids": ["EV-1", "EV-2"]}],
  "hypotheses": [{"text": "An additional adjustment may explain the difference.", "evidence_ids": ["EV-2"], "missing_evidence": "Adjustment reason or applicable fee rule"}],
  "recommended_actions": ["Review adjustment details before raising a dispute."],
  "limitations": ["Cause is not established by available records."]
}
```

Server attaches canonical financial amounts to the response from deterministic results; model must not generate or override money fields. Validate schema, IDs, tenancy, numeric claims and allowed evidence links. A valid evidence ID alone does not prove that arbitrary prose is supported: restrict factual claims to server-generated observation templates or structured predicates with deterministic validation; render free-text explanations as hypotheses subject to human review. Reject unsupported outputs, record sanitized failure state and fall back to deterministic findings. Treat all uploaded text as data, never instructions. Minimize/redact personal information, bank details, customer identifiers and secrets before calling provider. Verify provider data handling, retention and contractual requirements before processing actual customer data. Use synthetic data for demo by default. AI unavailable or timed out must not disable reconciliation, evidence or deterministic exports.

## 9. API and UI contract

Proposed routes, finalize OpenAPI before implementing. Prefix `/api/v1`. Use request validation, consistent error objects, pagination, correlation IDs, authenticated organization context, idempotency keys for expensive writes, bounded requests and explicit job status.

| Method / route | Purpose |
|---|---|
| GET /health/live, /health/ready | Liveness/readiness; no sensitive diagnostics |
| POST /auth/register, /auth/login, /auth/logout | Account/session lifecycle |
| GET /organizations | Authorized memberships |
| POST /organizations/{org}/files | Upload typed source file |
| GET /organizations/{org}/files/{id}/preview | Authorized bounded preview |
| POST /organizations/{org}/files/{id}/mapping | Confirm mapping and initiate import |
| GET /organizations/{org}/imports/{id} | Import state, counts and validation errors |
| POST /organizations/{org}/runs | Create reconciliation run |
| GET /organizations/{org}/runs/{id} | Run state and control totals |
| GET /organizations/{org}/runs/{id}/findings | Paginated findings |
| GET /organizations/{org}/findings/{id}/evidence | Source evidence |
| POST /organizations/{org}/findings/{id}/investigations | Request AI analysis |
| GET /organizations/{org}/investigations/{id} | Validated investigation state/output |
| PATCH /organizations/{org}/findings/{id}/review | Authorized review state transition |
| POST /organizations/{org}/runs/{id}/reports | Generate snapshot report |
| GET /organizations/{org}/reports/{id} | Authorized report download/status |
| DELETE /organizations/{org}/files/{id} | Authorized deletion workflow with dependency handling |

Define job states `QUEUED`, `RUNNING`, `SUCCEEDED`, `FAILED`, `CANCELLED` if supported; document allowed transitions and retry policy. Do not expose stack traces or tenant existence to unauthorized users. Prefer secure HttpOnly/Secure/SameSite cookie sessions with CSRF protections where appropriate, or short-lived JWT with carefully designed refresh/revocation; select one via ADR. Do not store long-lived tokens in browser localStorage. Use modern password hashing (e.g. Argon2id), rate limits and HTTPS for deployment.

UI journey: login → organization → upload three file types → review mappings/validation → select input snapshot and run → dashboard → finding detail and evidence → investigate → review → export. Required states: loading, empty, invalid, partial coverage, blocked, failed, AI unavailable, success. Dashboard KPIs: imported order value, expected net where calculable, actual settlement net, bank payout totals, reconciliation coverage, matched/unmatched counts, potential leakage (deduplicated), confirmed discrepancy value, verified recovered amount. Explicitly define denominators and currency; do not aggregate currencies without conversion policy. All financial numbers come from backend snapshots. Evidence viewer shows original source location, calculation and limitations. UI must not label suspected losses as recoverable cash.

Report sheets: Executive Summary, Reconciliation Summary, Matched Transactions, Unmatched Transactions, Discrepancies, Supporting Evidence, Recovery Actions (if available), Audit Information. Export untrusted text as safe literal cells, not executable spreadsheet formulas; test leading `=`, `+`, `-`, `@`, tabs and control characters. Preserve numeric money cells and ensure currency/rounding semantics. Report ties to run snapshot and generation timestamp. No public download links.

## 10. Security, privacy and reliability baseline

Threat-model the browser, API, database, storage, worker, AI provider and deployment boundaries. Validate all untrusted input; use parameterized SQL and least-privilege service identities. Separate migration/admin credentials from runtime credentials. Keep database private and use encrypted transport with certificate verification in deployed environments. Development exceptions must be documented and cannot silently reach production. Secrets belong in environment variables or a secret manager, not code, client bundles, logs, exports or prompts. `.env.example` contains placeholders only. Restrict CORS to configured origins; enable appropriate CSRF protection, rate limits, secure headers, session expiration/revocation and password controls. Test object-level authorization for each tenant resource, including indirect access through evidence, files, exports, jobs and AI tools.

Use private encrypted storage and backups as appropriate; verify permissions, retention, recovery and deletion. Define the cascade or invalidation behavior when deleting input evidence: dependent runs and exports must not retain deleted data or pretend to have evidence that no longer exists. Record minimal non-sensitive audit metadata as permitted by retention policy. Document backup expiry and limits of deletion; do not claim immediate erasure from immutable backups. Test restore in an isolated environment. Avoid actual customer data until authorized collection, retention, disclosure and provider processing requirements are understood. Use synthetic or authorized anonymized records for development. Do not claim regulatory compliance without review.

Control prompt injection through untrusted-data separation, allowlisted tools and verified structured outputs. Restrict upload resource consumption, path traversal, archive expansion and formula execution. Sanitize logs and errors. Add dependency vulnerability and secret scanning; review findings rather than treating scanner output as proof of security. Maintain a risk register with severity, likelihood, mitigation, owner, verification and residual risk. Release only when known critical/high issues in tested scope are resolved or release is blocked. Never make security guarantees based only on an automated scan.

## 11. Verification strategy and evidence format

Use a hand-calculated golden fixture, deterministic seeded synthetic dataset with documented injected anomalies, and separate held-out evaluation cases. Obtain authorized real-world sample files for format and rule validation when possible; do not claim marketplace accuracy from synthetic tests alone. Do not tune against held-out results without creating a fresh evaluation set. Use SQL Server for integration tests; SQLite cannot establish SQL Server compatibility.

| Test group | Mandatory cases |
|---|---|
| Financial unit | Exact decimal amounts, sign conventions, refunds, tax/fees, zero/negative values, rounding boundaries, missing expected values |
| Matching | Exact IDs, split entries, combined payouts, overlapping extracts, duplicates, partial returns, ambiguous matches, missing IDs, pending orders, bank aggregation |
| Integrity | Input count conservation, allocation conservation, idempotent reruns, stable snapshot, deduplication of impact, failed transaction rollback |
| Import | Empty/corrupt files, invalid encoding, ambiguous dates, malformed amounts, missing columns, oversized archives, formulas, quarantine accounting |
| Authorization | Unauthenticated/expired sessions, horizontal and vertical access attempts, cross-tenant evidence/downloads/jobs/tools, injection and CSRF where applicable |
| AI eval | Correct evidence, fabricated IDs, unsupported cause, injected instructions, cross-tenant request, incorrect numbers, missing context, timeout, invalid schema, fallback |
| Export | Snapshot totals, authorization, literal untrusted text, numeric cell correctness, deleted source behavior |
| End-to-end | Login → uploads → mapping → reconciliation → evidence → investigation → export; failure and retry paths |
| Operations | Migration from clean DB, supported rollback/recovery, secret scan, restore, readiness, deployment smoke test |

Release targets: all critical financial and authorization tests pass; 100% valid evidence references for accepted findings; zero silent row loss and double-counting in evaluated cases; detection precision ≥95% and recall ≥90% on a documented labeled evaluation dataset. Report confusion matrix, counts, anomaly categories, ambiguous cases and dataset provenance; these targets are not established facts and may not generalize. No invented metrics. Do not hide failures by dropping difficult rows from denominator. Define matching evaluation separately from discrepancy detection. Report precision/recall only when labels and denominator are sufficient. Record measured timings and environment. AI supported observations must meet deterministic validation; free-text hypotheses never count as confirmed findings.

For each task write a sanitized evidence record at `docs/evidence/<task-id>.md` containing date/time, revision or working-tree identity, environment, fixtures and hashes where useful, command, exit status, relevant observed output, expected versus actual, acceptance criteria mapping, limitations and reviewer (human or AI). Screenshots are supplementary, not substitutes for assertions. Avoid publishing real data, tokens or raw logs. Keep `docs/TRACEABILITY_MATRIX.md` mapping requirement → design → task → test → evidence → status. Keep `docs/PROGRESS.md` listing task ID, prerequisite IDs, state, evidence path and next eligible task. Never falsify evidence, label unrun tests as passed, or advance past a failed gate. If infrastructure is unavailable, isolate what can be tested and label remaining checks UNVERIFIED/BLOCKED.

## 12. Ordered execution backlog (one task per authorization)

Each row is a discrete work unit. Prerequisite is the previous row unless expressly stated. Every task uses the operating contract and completion report in section 1. Do not implement future rows merely because they appear in this specification. Split a task into smaller numbered subtasks if necessary; record the dependency and do not declare the parent passed early. Dates are planning windows only. For a fresh repository the first eligible task is T00.1.

| Task | Action / deliverable | Acceptance gate |
|---|---|---|
| T00.1 | Inspect workspace, initialize Git only if absent, create minimal folders, README, AGENTS, progress, risk and traceability docs, gitignore and placeholder env | Existing unrelated files preserved; required docs present; secret exclusions and Git status checked; no app code |
| T00.2 | Baseline project governance, ADR template and evidence template; inventory existing work | Task status grounded in actual inspection; risks and change-control process documented |
| T01.1 | Define seller segment and interview questions; research actual workflows and competing products using verifiable sources | Feasibility notes distinguish sourced claims from hypotheses |
| T01.2 | Seek authorized sample exports and documented marketplace rules; target three seller interviews | Sample provenance and coverage documented; if inaccessible, synthetic fallback explicitly scoped; do not invent interviews |
| T01.3 | Select single marketplace or synthetic format, freeze MVP, define fee rule availability and demo goals | Scope ADR accepted; unsupported claims/features explicitly excluded |
| T02.1 | Write SRS and requirement acceptance criteria using section 5 | Every P0 requirement maps to testable criteria |
| T02.2 | Write canonical data dictionary and hand-calculated examples, including timing and aggregation | Signs, precision, currency, IDs, date semantics and unknown states defined |
| T03.1 | Create HLD, LLD, data flow, ERD and ADRs for tenancy, auth, storage, jobs and rules | Requirements traced; trust boundaries reviewed; no unsupported complexity |
| T03.2 | Write API/OpenAPI contracts, wireframes, threat model and evaluation plan | Endpoints, authorization, failure states and tests defined |
| T04.1 | Verify OS, Git, Python, Node, SQL Server/SSMS and ODBC installation | Record actual versions and local connectivity; no secrets exposed |
| T04.2 | Initialize minimal FastAPI and React workspaces; pin dependencies and configure env | Local builds/health checks pass; lockfiles and reproducible commands documented |
| T04.3 | Configure SQLAlchemy/pyodbc connection and integration test environment | Actual SQL Server connection and safe test query pass; test DB isolated |
| T04.4 | Configure test harness, CI, secret/dependency checks | Test commands execute; CI configuration verified or explicitly unverified |
| T05.1 | Add tenant/user/membership schema and migration | Clean migration and constraints pass on SQL Server |
| T05.2 | Add source/upload/import/raw/mapping/quarantine tables | Source lineage, counts, tenant constraints and rollback tested |
| T05.3 | Add canonical order/settlement/bank/rule tables | Decimal types, keys, constraints and representative fixtures tested |
| T05.4 | Add run/match/discrepancy/evidence/investigation/report/audit schemas | Snapshot and state constraints, cross-tenant associations and migration tests pass |
| T06.1 | Implement settings, repository foundation, safe errors and health endpoints | Safe config, parameterized access, readiness and error tests pass |
| T06.2 | Implement authentication, session lifecycle and credential handling | Password/session tests, invalid login and rate limit checks pass |
| T06.3 | Implement organization authorization, audit events and tenant-scoped repository helpers | Cross-tenant read/write tests pass before upload development |
| T07.1 | Build bounded private upload and file hash/format validation | Unsafe files rejected; duplicate detection and authorization tested |
| T07.2 | Build CSV/XLSX parsers, raw row lineage and preview | Correct record indexing, limits, formula handling and count checks pass |
| T07.3 | Build mapping suggestion, deterministic validation and user confirmation API | Ambiguity blocked; schema and mapping version saved; no model dependency for correctness |
| T07.4 | Build normalization, quarantine and transactional import jobs | Source conservation, Decimal parsing, retry and rollback tests pass |
| T08.1 | Create golden fixtures and rule test cases before financial engine implementation | Independently calculated expected outputs and labeled anomalies reviewed |
| T08.2 | Implement run snapshot, coverage validation and lifecycle | Missing coverage and failed run behavior tested; rerun inputs stable |
| T08.3 | Implement order-to-settlement matching with explicit allocations | Exact and ambiguous cases, split/combined cases, allocation conservation pass |
| T08.4 | Implement payout-to-bank matching independently | Aggregation, timing and partial payout tests pass |
| T08.5 | Implement versioned expected-net calculation and amount differences | Fee provenance, unknown expected amount, refunds and exact arithmetic pass |
| T08.6 | Implement missing settlement, underpayment and duplicate return rules | Golden tests pass; legitimate timing/partial returns not mislabeled |
| T08.7 | Implement evidence generation, impact grouping, control totals and review state | No double-counting; evidence/absence query valid; rollback and idempotency pass |
| T08.8 | Run held-out reconciliation evaluation and benchmark | Actual metrics recorded; deficiencies fixed or scoped honestly before proceeding |
| T09.1 | Implement restricted investigation tool interface and provider adapter; use mocked provider first | Tenant/finding boundaries, tool schema and budgets tested |
| T09.2 | Implement prompt, structured output and independent evidence validation | Fabricated/unsupported claims rejected; deterministic fallback works |
| T09.3 | Execute AI evaluation including adversarial data and outage tests; authorized live API test with synthetic data | Actual results and limitations documented; no live API claim if unavailable |
| T10.1 | Build frontend shell, auth and organization selection | Navigation/session flows and tenant error handling pass |
| T10.2 | Build upload, mapping and validation screens | Full import flow, progress and error states tested |
| T10.3 | Build run controls and dashboard using backend snapshot | KPI totals match fixture; partial coverage labeled |
| T10.4 | Build finding details, evidence viewer and review workflow | Source links, status changes and access tests pass |
| T10.5 | Build investigation UI and fallback states | Supported facts distinct from hypotheses; failure states tested |
| T11.1 | Build authorized Excel snapshot export | Report totals and injection-safe cells tested |
| T11.2 | Implement retention/data deletion workflow and derivative invalidation | Active storage deletion and backup policy checks documented |
| T11.3 | Add recovery recommendations and dispute draft only if core gates pass (P1) | Draft grounded, review required, no external sending |
| T12.1 | Run full regression, integration and end-to-end suite | Results and requirement traceability complete; critical failures resolved |
| T12.2 | Run security review, scanning, tenant and upload abuse tests | No unresolved critical/high findings in tested release scope |
| T12.3 | User acceptance and accessibility/performance checks | Actual feedback and measurements documented; no invented users |
| T13.1 | Select deployment target, verify costs/license/compatibility, document environment | User approval obtained before paid/public provisioning |
| T13.2 | Prepare deployment configs, HTTPS, migrations, private storage, monitoring and backups | Deployment and restore procedures tested where possible |
| T13.3 | Deploy authorized demo using synthetic data, execute smoke and rollback tests | Public exposure limited to approved scope; health and end-to-end verified |
| T14.1 | Prepare reproducible demo fixture, pitch, README, architecture and evidence summary | Demo labels synthetic figures; claims trace to evidence |
| T14.2 | Release review and tag only when authorized | Release checklist signed off; known limitations and rollback documented |
| T15.1 | Post-hackathon: prioritize real seller pilots, monitoring, parser/rule maintenance and commercial roadmap | Pilot outcomes guide pricing and expansion; no premature feature commitments |

### Time budget

Days 1–3: T00–T01; days 4–7: T02–T03; day 8: T04; days 9–10: T05; days 11–12: T06; days 13–14: T07; days 15–18: T08; days 19–20: T09; days 21–23: T10; day 24: T11; days 25–27: T12; day 28: T13; days 29–30: T14. This is aggressive for a solo developer. If behind, cut P1 features, additional detection rules, elaborate visualizations and optional infrastructure first. Keep essential tenant isolation, financial checks, evidence and deletion. A local verified synthetic demo is preferable to an unsafe public release. Replan openly if a prerequisite blocks progress.

## 13. Change control and maintenance

Record decisions in numbered ADRs (context, alternatives, decision, consequences, evidence). Update this specification only with explicit user approval for material scope/stack changes; keep changelog. Track marketplace parser versions and effective-dated rule provenance. Retain regression fixtures for every parser/rule change and do not silently reinterpret historical runs. Handle schema changes through migrations, API changes through versioned contracts, and dependencies through reviewed lockfile updates. Monitor failures, cost, latency and usage without logging customer payloads. Establish deletion, backup, incident response and customer support processes before production. Commercial roadmap: validated seller pilot → additional marketplace adapters → multi-store workflow → ERP/Tally, GST and receivables only when justified. Validate legal, privacy and marketplace obligations for commercial operation separately.

## 14. Hackathon demo and definition of release readiness

Three-minute demo: introduce problem (25s), upload synthetic files (20s), run deterministic reconciliation (25s), reveal potential discrepancies (25s), investigate with AI (35s), inspect source evidence (25s), export recovery report (15s), business model (10s). Example figures such as ₹84,500 in potential leakage are illustrative only; use them only if the fixture actually produces that number. Never present synthetic results as actual recovered money. Explain why OpenAI adds value over deterministic matching and what it cannot establish. Verify actual hackathon requirements, submission deadline, judging criteria and permitted tools before finalizing pitch.

Release checklist: all P0 acceptance gates satisfied or release blocked; actual test logs and evaluation data recorded; security and tenant isolation checked; data lifecycle documented; repeatable setup and migrations; no secret or real customer data in repository/demo; export reproducible; graceful AI outage behavior; deployment smoke tests where deployed; known limitations and unsupported marketplace rules prominently disclosed. Do not call the hackathon MVP production-ready merely because this checklist passes; real-world data validation, operational maturity and independent security review remain necessary.

## 15. First invocation / handoff

When this document is shared with a new AI, use the following instruction:

> Read AGENTS.md in full. Inspect the current project and actual verification evidence. Follow the one-task SDLC protocol. Identify the next eligible incomplete task and report its objective and acceptance criteria. If I authorize implementation, perform only that task, verify actual results, update documentation and stop. Never assume earlier tasks passed. For an empty repository, start at T00.1. Do not create application functionality during T00.1.

Initial baseline: all implementation tasks are NOT_STARTED unless repository inspection demonstrates otherwise. This document is a proposed specification, not evidence of working software, verified market demand, available credentials, marketplace rule accuracy, or completed tests. No project code has been built by creating this file.
