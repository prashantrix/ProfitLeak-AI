# ProfitLeak AI — Master AI Development Specification

**Version 2.2 · Owner-approved revision 18 December 2026 · Submission deadline 28 December 2026**

v2.2 · [ADR-0008](docs/decisions/0008-no-duckdb-pandas-decimal.md) records in-memory reconciliation with pandas and Python Decimal.

**Find it. Investigate it. Recover it.** Build a single-user hackathon demo that explains discrepancies between synthetic INR orders, settlement entries and bank transactions. A user must be able to follow each finding back to the records and arithmetic that produced it.

## 1. Operating contract

Read this file fully before working. It and the [accepted decisions](docs/decisions/README.md) govern the December sprint. They supersede conflicting requirements, technology choices, task gates and timelines in earlier plans, design drafts, governance notes and progress records. Earlier work and evidence remain historical. A previously blocked design task does not block the revised sprint. Do not carry obsolete acceptance checks forward.

1. Inspect the actual workspace, Git status, available tools, [progress](docs/PROGRESS.md), relevant decisions, risks, traceability and evidence. Check prerequisites against the applicable revision. Surface contradictions.
2. Use Caveman for this project. For coding also use ECC and Ponytail. Use the Find Skills Package only if no available skill fits. Discovery does not authorize installation.
3. Select the first eligible incomplete task in section 12 unless the user specifies another eligible task. Without implementation authorization, propose the next task only. State its ID, objective, scope, dependencies, files, risks and acceptance criteria.
4. Execute one authorized task only. Preserve unrelated changes. Use the smallest maintainable solution, add relevant pytest tests with code and examine actual results. Check financial accuracy, security and the diff.
5. Record sanitized evidence and update applicable project records. Stop after the task. Do not proceed automatically, reset Git, overwrite user work, expose credentials, provision paid services, contact others, deploy or submit externally without authorization. Commit and push only when authorized. Review before merging.
6. Use NOT_STARTED, IN_PROGRESS, BLOCKED, UNVERIFIED and PASS. PASS requires observed acceptance evidence. Unavailable tests stay unverified. Do not invent sample provenance, interviews, results, metrics or approvals.

## 2. Scope

Use [ADR-0001](docs/decisions/0001-synthetic-mvp.md) for the synthetic INR choice only. No authorized marketplace exports or completed interviews were available at the revision date. Do not claim real marketplace support, customer demand, recovery or production readiness.

**P0** covers reproducible synthetic input generation, an independently calculated labelled golden fixture, safe three-file upload and validation, deterministic matching, evidence-backed findings, Streamlit results and evidence views, optional AI explanations with a mandatory rule-based fallback, Excel export, pytest verification, CI, scheduled regression, synthetic-only public demo mode and pull-request review under [ADR-0007](docs/decisions/0007-submission-readiness.md). The three planned rules and the deadline contingency are defined below.

**Outside P0** are accounts, authentication, tenancy, organization membership, standalone frontend or API services, database migrations, persistent audit history, data-deletion workflows, background infrastructure and durable run history. Temporary-file cleanup remains mandatory. Defer additional detectors, live integrations, real financial data, automated disputes, payments, billing, forecasting, ERP/GST reconciliation and OCR. No external actions by the model.

## 3. Stack and execution

| Component | Responsibility |
| --- | --- |
| Python and Streamlit | One local application with uploads, explicit run action, synchronous progress, results, evidence, explanations and download |
| pandas | Parse and transform records while preserving source text, identifiers and signs |
| Run storage | Process uploads in memory without creating a database file |
| Python Decimal | Financial calculations from decimal strings, explicit precision and rounding |
| OpenAI SDK | Optional explanation of verified findings only |
| OpenPyXL | XLSX handling and Excel report creation |
| pytest | Local repeatable checks against independent controls |

Use [in-memory processing](docs/decisions/0008-no-duckdb-pandas-decimal.md), [account-free access](docs/decisions/0003-account-free-access.md), [transient files](docs/decisions/0004-transient-uploads.md), [synchronous processing](docs/decisions/0005-synchronous-processing.md) and [versioned rules](docs/decisions/0006-versioned-financial-rules.md). Keep processing and financial logic callable independently of Streamlit and the model. No React, SQL Server, Alembic, separate backend, worker or queue is required.

## 4. Inputs and golden truth

- Use fictional INR orders, settlement entries and bank transactions. Support CSV and XLSX for the three source types. A versioned synthetic fee rate card CSV is rule configuration, not a fourth required user upload.
- The [dictionary](docs/DATA_DICTIONARY.md), [examples](docs/WORKED_EXAMPLES.md) and [SRS](docs/SRS.md) remain references where consistent with this revision. Omit `organization_id` entirely. Business identifiers belong to the current run, store and currency. Keep account aliases and transaction references as data fields only.
- Generate synthetic data reproducibly from a documented seed. Label planted errors and legitimate controls separately. Keep the golden fixture small enough to calculate by hand. Record expected links, source references, signed amounts, findings, exclusions and control totals independently of the engine. Never feed answer labels into matching logic or generate expected results with the implementation under test.
- Reviewed synthetic test inputs, expected results and rule configuration may be versioned in Git. This exception never covers user uploads, temporary databases, run outputs or secrets.

## 5. Import, validation and lifecycle

Require all three input types. Bound file sizes, rows, columns and archive expansion. Verify format and required columns. Reject unsafe or ambiguous input clearly. Never execute formulas, macros or external links. Preserve IDs as text and reject lossy conversions. Retain CSV logical record index or XLSX sheet and physical row, source identifier and component references.

Show parsed, accepted and rejected row counts with reasons. Accepted plus rejected must equal parsed rows. Count normalized entries separately. Flag incomplete coverage and withhold unsupported conclusions. Preserve missing values as unknown. Do not turn null into zero.

Process uploads in memory. Keep any temporary files in a private directory outside the repository and synced folders. Release upload buffers and remove any temporary files on success, error or interruption. Keep only the current results and minimum supporting evidence in session memory for viewing, explanations and downloads. Clear stale results on replacement, reset or session end. No persistent caches, uploaded data, report files or databases by default. User-initiated downloads are explicit exports.

## 6. Financial integrity

- Use Python `Decimal` from strings for money. Round commission to two decimal places with `ROUND_HALF_UP`. Never use binary float for monetary calculations. Preserve signed ledger and bank movements. Add negative deductions once. Define currency rounding points, tolerance and cutoff semantics explicitly.
- Pin `RULES_VERSION`, the fee rate card identity and effective interval, input identities, coverage and cutoff for each run. Store `RULES_VERSION` on **every finding**, including findings without a fee calculation. Carry it into the evidence view and Excel export.
- Select an independent synthetic rate using documented applicability and effective dates. Use inclusive start and exclusive end. Record the rate card row and inputs used. Missing, overlapping or unsupported rules leave affected expectations unknown. Never use an observed charge as its own independent justification.
- Match order items to signed ledger entries using trusted identifiers. Aggregate ledger postings by payout and reconcile bank movements separately. Require explicit allocations for splits and combined receipts. Conserve amounts. Never auto-confirm a match from amount and date alone.
- Keep competing matches, overlapping extracts, reversals, legitimate partial returns and timing differences visible. Deduplicate economic impact across rules. Exclude unresolved overlaps from totals and explain why. Never count overpayments as losses. A balanced bank payout does not establish correct item fees.

## 7. Detection and evidence

| Rule | Required evidence and controls |
| --- | --- |
| REC-001 missing settlement | Eligible order, strictly elapsed deadline, complete statement coverage and no matching entry. Cite the triggering row, search keys, bounded interval and absence check. No invented row or zero payment. |
| REC-002 underpayment | Independently supported expected net minus actual net exceeds the recorded tolerance. Show exact signed delta. At tolerance, on overpayment or with missing inputs, do not flag underpayment. |
| REC-006 duplicate return deduction | Distinct debits net of reversals exceed the allowance for one verified return. Distinguish a repeated export or legitimate split. Count a shared shortfall once. Subject to the Dec 20 gate. |

Each finding must identify the rule and version, run context, source rows or bounded absence, business IDs, applicable calculation and operands, expected and actual amounts and delta where known, coverage, uncertainty and impact group. Keep source facts separate from inference. A discrepancy is a candidate for review. Recovery requires independent receipt evidence. Never present synthetic values as real cash recovered.

## 8. Streamlit experience

Upload orders, settlements and bank transactions. Validate, then run synchronously with a visible progress indicator. Display clear empty, invalid, incomplete, failed and successful states. Never publish a failed run as complete. Avoid rerunning work or calling the provider on unrelated page interactions.

Show synthetic INR labels, source counts, coverage denominators and gaps, supported totals, matched and unmatched records, discrepancies and deduplicated potential impact. Drill from a finding to its original source location, calculation and limitations. Show which detectors ran and identify any disabled rule. Keep the core workflow keyboard accessible.

## 9. Explanation and export

Financial facts come exclusively from deterministic code. Give the OpenAI SDK only the minimum synthetic evidence for the selected finding. Treat uploaded text as untrusted data. Never send raw uploads, secrets or identifying bank details. The model has no database, filesystem, write or external-action authority. Validate evidence references and claims. Render financial values from the engine. Label uncertain interpretations and reject unsupported statements.

Provide a rule-based explanation when no key is configured, the provider fails or times out, or output fails validation. Label the explanation source. Matching, evidence and export must work offline without a model.

Generate an in-memory OpenPyXL workbook from the same run. Include summary and control totals, matches, unmatched records, findings, supporting evidence, rule versions, coverage and limitations. Preserve numeric money cells and write untrusted text as safe literals. Test formula-like prefixes and control characters. Reopen the workbook and compare it with the run.

## 10. Security boundaries

Local use requires no accounts. For an authorized deployment only, a single optional shared password may come from Streamlit secrets. Keep passwords, SDK keys, local secrets files and private inputs out of Git, UI errors, prompts and logs. Never ask for secrets in chat. The demo is single-user and synthetic only. It offers no isolation between different users. No public deployment or submission is implied by this plan.

## 11. Verification and evidence

Run relevant pytest cases locally. For the engine compare exact matches, omissions, detections, signed totals and non-overlapping impact with the golden fixture. Include negative controls, rounding and time boundaries, incomplete coverage, split and combined movements, ambiguous references, repeated rows and reproducible reruns. Report failed and unrun cases explicitly. Do not remove difficult cases to claim a pass.

Use sanitized records under `docs/evidence/<task-id>.md` with time, revision, environment, fixtures and hashes where useful, commands, exit codes, expected versus actual, acceptance mapping, limitations and reviewer. Keep progress, risks and traceability grounded in observed work. Earlier benchmark, release and infrastructure targets are not December submission gates. No unsupported accuracy or speed claims.

## 12. Ordered execution backlog (one task per authorization)

**Deadline: 28 December 2026.** This schedule replaces the previous backlog and time budget. Dates are in India local time. New task IDs distinguish this sprint from historical evidence. The first sprint task is D01.

| ID | Dates in December 2026 | Deliverable | Acceptance evidence |
| --- | --- | --- | --- |
| D01 | Dec 15–16 | Synthetic data generator and hand-calculated golden fixture with labelled planted errors | Repeatable seed, documented synthetic rate card, independent expected matches, findings, controls and signed totals |
| D02 | Dec 17–20 | Matching engine, REC-001 and REC-002 | Exact scoped golden comparison with pytest |
| D03 | Dec 17–20 | REC-006 and three-rule totals | Full golden comparison, fresh held-out evaluation and recorded scope decision at the Dec 20 gate |
| D04 | Dec 17–20 | Input robustness and benchmark variance | Perturbation checks, unchanged fixture outputs and measured runs |
| D05 | Dec 21–23 | Streamlit upload, results and evidence views | Demonstrate the three-file flow, synchronous progress, controlled failures and traceable findings |
| D06 | Dec 24–25 | AI explanations with rule-based fallback | Demonstrate grounded output and offline fallback |
| D07 | Dec 24–25 | Excel export | Reopened workbook matching run totals |
| D08 | Dec 26 | Demo video and README | Reproducible demo instructions and video showing synthetic data, supported rules and limitations |
| D09 | Dec 27 | Buffer | Address outstanding issues within approved scope and rerun affected checks, or record that the buffer was unused |
| D10 | Dec 28 | Submit | Verify the final package and submission requirements. Submit only with explicit authorization and record actual confirmation. |

**Dec 20 gate.** If the engine has not passed the golden fixture by the end of Dec 20, cut detection scope to **REC-001 and REC-002 only**. Disable REC-006 for the demo, retain its original cases and results, disclose the cut in the UI, export and README, and rerun pytest for the retained scope. Record any remaining failures honestly. The cut does not waive matching, evidence, Decimal accuracy or protection against double-counting.

## 13. Completion report

Report the task ID and objective, status, changed files, implementation decisions, each acceptance result with evidence, commands and exit codes, tests passed, failed and skipped, financial and security review, limitations, progress and traceability, Git state and next eligible task. Stop without starting it.
