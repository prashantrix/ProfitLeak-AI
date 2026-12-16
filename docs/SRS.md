# ProfitLeak AI software requirements specification

**T02.1 · 15 December 2026 · Synthetic INR MVP**

An authorized marketplace operator must be able to explain how a payout relates to orders, settlement entries and bank receipts. A reviewer must be able to reproduce a finding from the same evidence, record a decision and export the result.

[AGENTS.md](../AGENTS.md) defines the requirements and [ADR-0001](decisions/0001-synthetic-mvp.md) fixes the scope. Seventeen requirements are P0. FR-016 is deferred. These are future acceptance checks. See the [traceability matrix](TRACEABILITY_MATRIX.md) for delivery tasks and test status.

## Operating conditions

- Use one synthetic INR dataset per run with three source types. Mark inputs, dashboard, investigations and exports synthetic. Real marketplace connections, customer data, external actions and claims of commercial recovery remain excluded.
- Start from an authenticated organization context. Check current membership and permission on every operation, including background jobs, tool calls and downloads. The operator and reviewer describe activities. They do not prescribe separate application roles.
- Test each import in CSV and XLSX. For each source record retain the file hash and logical CSV record index or XLSX sheet and physical row. Keep raw evidence immutable during analysis, subject to authorized deletion.
- Use only versioned fictional rules independent of ledger deductions. Freeze rule applicability, cutoffs, coverage and configuration per run. Use exact signed amounts and never subtract a negative charge twice. Never substitute zero for unknown money.
- Compare against independently calculated fixture controls. Keep evidence states SUPPORTED, PARTIAL and INSUFFICIENT separate from review states NEEDS_REVIEW, CONFIRMED, DISMISSED and RESOLVED. Only verified credits or receipts support recovery amounts.

## Acceptance scenarios

Run each condition in a row separately and record its result under the check ID. Use two isolated organizations with overlapping business identifiers. Run the access-denial cases across all applicable resources. Reproduce backend results on SQL Server and verify the user journey in the browser.

## Access and imports

### FR-001 — Authentication and organization membership (P0)

| Check | Test action or condition | Required outcome |
| --- | --- | --- |
| AC-001A | Sign in with valid credentials and select an active membership. | The user can access permitted resources in that organization. Logout revokes the session. |
| AC-001B | Repeat with invalid credentials, an expired session, inactive membership, insufficient privileges or a foreign resource ID. | Deny access. Reveal no foreign tenant information and leave its state unchanged. Apply this check to every file, job, tool, report and indirect evidence link. |

### FR-002 — Import orders (P0)

| Check | Test action or condition | Required outcome |
| --- | --- | --- |
| AC-002A | Import equivalent order files containing multiple items per order in each supported format. | Order and item identities, dates, lifecycle, currency and proceeds agree with the source. Every item resolves to its file and row. |
| AC-002B | Include a missing essential identifier and a valid row with an absent optional value. | Quarantine the invalid row with its reason. Keep the valid row and its missing value as null. |

### FR-003 — Import settlement entries (P0)

| Check | Test action or condition | Required outcome |
| --- | --- | --- |
| AC-003A | Import a payout containing signed charges, refunds, credits and split entries. | Preserve separate entries, component signs, dates, types, currency and available payout, order, item and event references. Signed totals match the independent control. |
| AC-003B | Include a malformed amount beside two legitimate equal charges. | Quarantine the malformed entry. Retain both valid charges with separate lineage. |

### FR-004 — Import bank transactions (P0)

| Check | Test action or condition | Required outcome |
| --- | --- | --- |
| AC-004A | Import a bank credit, a debit and a reversal for a fictional account alias. | Dates, signs, currency, transaction identifiers and available payout references match the source. Net movement agrees with the control. |
| AC-004B | Import a credit lacking an optional payout reference alongside an equal-value payout. | Keep the missing reference null. Amount and date alone cannot confirm a match. |

### FR-005 — Validate uploads (P0)

| Check | Test action or condition | Required outcome |
| --- | --- | --- |
| AC-005A | Submit valid files at each configured size, row, column and cell boundary, then repeat identical bytes in the same organization and source. | Accept supported content within limits into private storage. Compute SHA-256 and identify duplicates without double importing. |
| AC-005B | Exceed each limit separately. Try empty files, mismatched formats, corrupt or encrypted archives, excessive expansion, unsafe paths, macros, monetary formulas, external links and unsupported encodings. | Reject unsafe input with no published import or executed content. Formula-based money cannot enter as a trusted cached value. Duplicate checks reveal nothing across organizations. |

### FR-006 — Map columns (P0)

| Check | Test action or condition | Required outcome |
| --- | --- | --- |
| AC-006A | Preview a valid file, resolve columns and confirm a complete mapping. | Show a bounded preview and persist the mapping version, source type and confirming actor before import. |
| AC-006B | Leave an ambiguous date, duplicate candidate column or required field unresolved, or skip confirmation. | Block normalization and explain what needs correction. A later mapping revision leaves earlier snapshots unchanged. |

### FR-007 — Normalize records (P0)

| Check | Test action or condition | Required outcome |
| --- | --- | --- |
| AC-007A | Process mixed valid, malformed and multi-entry rows using the confirmed locale. | Every parsed source row has one disposition. Valid plus quarantined equals parsed. Count normalized entries separately and preserve raw lineage and rejection reasons. |
| AC-007B | Interrupt persistence and retry the same import. | No partial successful batch or duplicate rows appear. The retry reproduces counts and signed control totals. |

## Reconciliation and evidence

### FR-008 — Reconcile transactions (P0)

| Check | Test action or condition | Required outcome |
| --- | --- | --- |
| AC-008A | Run the independently labelled fixture twice with pinned batches, mappings, parser and rule versions, coverage dates and configuration. | Match order items to signed entries by trusted keys. Independently reconcile payout aggregates to bank movements. Allocations conserve money. Both runs match expected links, findings and totals. |
| AC-008B | Exercise ambiguous keys, overlapping extracts, partial bank receipts, repeated job requests and a forced write failure. | Leave ambiguous or incomplete matches visible. Retries cannot duplicate allocations or impact. A failed transaction publishes no complete results. |

### FR-009 — Detect missing settlements (P0)

| Check | Test action or condition | Required outcome |
| --- | --- | --- |
| AC-009A | Run REC-001 for an eligible item after its due window with complete coverage and no corresponding entry. | Produce one candidate linked to the order, snapshot, searched keys, interval and bounded absence query. |
| AC-009B | Repeat at the cutoff, with a pending order, an eligible match, an ambiguous candidate or a statement gap. | No missing-settlement finding. Distinguish matched, pending and incomplete cases. Never invent a missing source row. |

### FR-010 — Detect duplicate deductions (P0)

Under synthetic-1, verify a return only when a RETURNED_PARTIAL or RETURNED_FULL
order item has a REFUND posting with the same item ID and nonblank return ID as
the deduction. Use the [current return contract](DATA_DICTIONARY.md#current-synthetic-1-return-contract).
Sum distinct RETURN_DEDUCTION debits net of linked offsets for each event.
Subtract manifest return_allowance (INR 20.00). REC-002 and REC-006 both use
manifest amount_tolerance (INR 1.00). Report the full excess only when strictly
above tolerance, even if the excess comes from one large debit.

| Check | Test action or condition | Required outcome |
| --- | --- | --- |
| AC-010A | Run REC-006 with distinct debits for the same verified return exceeding its independent allowance. | Flag only the unsupported excess and link the return, rule and debits. A coincident REC-002 finding cannot increase the same impact twice. |
| AC-010B | Repeat with overlapping exports, distinct partial returns, legitimate split charges or uncertain event identity. | No confirmed duplicate based on repeated rows or equal values. Preserve rows and exclude unresolved overlap from potential leakage. |
| AC-010C | Supply an unverified deduction or a blank return ID. | List UNVERIFIED_RETURN cases with PARTIAL evidence and debit rows. Show case and debit counts. Exclude them from findings and overcharges. |
| AC-010D | Combine a fee excess and return excess on one item. | Report the overlap and count each distinct component once in one item group. Keep REC-001 unpaid exposure pending review separate. |

### FR-011 — Detect amount discrepancies (P0)

| Check | Test action or condition | Required outcome |
| --- | --- | --- |
| AC-011A | Run REC-002 with complete inputs and an independent effective fictional fee rule. | Expected net minus actual net equals the exact signed control delta. Flag underpayment only above tolerance. Display rule version, operands and rounding. |
| AC-011B | Test equality at tolerance, overpayment, missing inputs, expired rules and a reported fee without independent support. | No underpayment at or below tolerance. Keep overpayments separate. Unsupported expectations remain unknown and cannot establish excessive fees. |

### FR-012 — Evidence lineage (P0)

| Check | Test action or condition | Required outcome |
| --- | --- | --- |
| AC-012A | Open every finding and perform a permitted review transition. | Resolve source hash, file, row or bounded absence, transaction IDs, snapshot, coverage, calculation and version. Preserve actor, time and review history separately from evidence sufficiency. |
| AC-012B | Substitute a broken or foreign reference, attempt an unauthorized review or mark recovery without a receipt. | Block unauthorized changes and unsupported evidence claims. No accepted finding has a broken link. Review status alone never creates recovered value. |

## Investigation and reporting

### FR-013 — AI investigation (P0)

| Check | Test action or condition | Required outcome |
| --- | --- | --- |
| AC-013A | Request an investigation for an authorized finding and inspect the provider payload, tool calls and rendered response. | Exclude personal identifiers, bank details and secrets from provider context. Use allowlisted read-only tools bounded by server-enforced tenant, run, finding, timeout and call limits. Validate schema, evidence ownership and factual predicates. Attach canonical amounts server-side. Label hypotheses and missing evidence. |
| AC-013B | Test embedded instructions, foreign IDs, unsupported prose with valid citations, invented numbers, invalid schema, timeout and provider outage. | Reject invalid output and unauthorized calls, record a sanitized failure and show deterministic evidence. Reconciliation and export remain usable. No model action writes financial state or sends disputes. |

### FR-014 — Dashboard (P0)

| Check | Test action or condition | Required outcome |
| --- | --- | --- |
| AC-014A | Select a successful run and compare every displayed KPI with its snapshot. | Show synthetic INR, order value, computable expected net, settlement net, bank totals, coverage, matched and unmatched counts, deduplicated potential impact, confirmed discrepancies and verified recovery separately. |
| AC-014B | Open empty, partial and failed runs, including a zero denominator and unsupported currency. | Display coverage limitations and unavailable values explicitly. Never show a complete total for a failed run, mix currencies or imply suspected losses are recoverable. |

### FR-015 — Excel export (P0)

| Check | Test action or condition | Required outcome |
| --- | --- | --- |
| AC-015A | Generate and download the workbook for an authorized completed run, then reopen it independently. | Required sheets, counts, numeric money cells, findings, evidence and totals match the same snapshot. Include generation time and synthetic INR labels. |
| AC-015B | Supply untrusted text beginning with =, +, -, @, tab or control characters and attempt a foreign download. | Untrusted text never becomes an executable formula. Negative numeric amounts remain numeric. Deny unauthorized access and provide no public link. |

### FR-016 — Recovery recommendations and drafts (P1 deferred)

| Check | Test action or condition | Required outcome |
| --- | --- | --- |
| AC-016A | If P1 is later authorized, prepare a suggestion based on a supported finding. | Show the evidence and limitations for human review. Draft creation has no financial side effects. |
| AC-016B | Attempt automatic submission or an unsupported recovery claim. | No external transmission or fabricated recovery. This capability remains outside the frozen MVP. |

## Accountability and lifecycle

### FR-017 — Audit history (P0)

| Check | Test action or condition | Required outcome |
| --- | --- | --- |
| AC-017A | Exercise sign-in, upload, mapping, import, run, investigation, review, export and deletion, including denied or failed attempts. | Record actor when known, UTC time, authorized scope, action, target, outcome and correlation ID. Distinguish retries and outcomes. |
| AC-017B | Inspect audit entries and error logs with synthetic sensitive markers and request another organization’s history. | No credentials, tokens, raw rows, bank details or prompt payloads appear. Deny foreign access. |

### FR-018 — Data deletion (P0)

| Check | Test action or condition | Required outcome |
| --- | --- | --- |
| AC-018A | Delete an authorized source with dependent records, findings, investigations and reports. | Remove active files, rows and derivatives. Invalidate affected runs, jobs and downloads. Retain only permitted minimal audit metadata. Document backup expiry and restore handling. |
| AC-018B | Attempt foreign deletion, interrupt cleanup, retry it and inspect restored data under the retention policy. | Foreign data remains unchanged. Incomplete cleanup cannot report success. Retries converge without resurrecting deleted data or claiming immediate backup erasure. |

## Dashboard and workbook controls

Calculate order matching coverage as the number of distinct eligible items fully allocated to settlement entries divided by all eligible items in the snapshot. Count each eligible item once regardless of split entries. Show both counts, unresolved items, excluded items and reasons. An empty denominator displays unavailable. Report statement coverage dates separately. Gaps in those dates, unknown eligibility or quarantined inputs affecting scope require a partial coverage warning even at full matching coverage.

Show the count of items with supported expectations alongside the expected subtotal. Group overlapping findings by financial impact and exclude unresolved overlaps with a visible reason. Never sum candidate, confirmed and recovered values into a single loss figure.

Require Executive Summary, Reconciliation Summary, Matched Transactions, Unmatched Transactions, Discrepancies, Supporting Evidence and Audit Information sheets. Include Recovery Actions only when available. Every sheet must refer to the same run. A newer upload cannot silently change an earlier report.

## Nonfunctional acceptance targets

These are provisional release targets under sections 5 and 11 of the master specification. Record actual evidence, scope and limitations. Changes to targets require an ADR.

| ID | Area | Verification and acceptance |
| --- | --- | --- |
| NFR-001 | Financial integrity | Compare hand-calculated controls to persisted SQL Server values, API decimal strings, dashboard and workbook. Require exact decimal equality under the pinned rule, zero silent row loss, zero double-counted impact and 100% valid evidence references for accepted findings. Test signed refunds, zero, negatives and rounding boundaries. All critical financial tests must pass. |
| NFR-002 | Detection quality | Score held-out synthetic labels independently from matching. Report TP, FP, FN and TN, class counts, ambiguous cases, provenance and denominator policy. Retain difficult cases. Target precision TP/(TP+FP) ≥95% and recall TP/(TP+FN) ≥90%. Undefined or insufficient denominators leave the target unverified. Record matching errors separately. |
| NFR-003 | Performance | Time processing of 10,000 synthetic orders and accompanying ledger and bank records from the start of local import processing through publication of reconciliation totals. Exclude AI, user interaction and network time. Target ≤60 seconds. Report hardware, software, row counts, fixture version, timing boundaries, exclusions and elapsed time for each measured run. |
| NFR-004 | Security and privacy | Require all critical authorization tests to pass. Test indirect object access, input validation, rate limits, session revocation, CSRF where applicable, least privilege, private storage and redaction. Inspect deployed transport settings, client bundles and dependency and secret scan findings. Block release for any known unresolved critical or high issue in tested scope. Missing checks remain unverified. |
| NFR-005 | Usability and accessibility | Complete the journey using a keyboard at recorded narrow and wide viewport sizes. Require visible focus, no keyboard traps, readable statuses and reachable controls. Induce loading, empty, invalid, blocked, partial, failed, AI-unavailable and successful states. Verify each error explains the next safe action without internal diagnostics. |
| NFR-006 | Reliability and recovery | Interrupt and retry import, reconciliation, investigation and report jobs. Verify persisted state, bounded retries, consistent status after restart and no duplicate successful results. On actual SQL Server test clean migrations, supported recovery, isolated backup restore and deletion safeguards. Check readiness and authorized deployment smoke tests where applicable. |

## Verification boundary

For the end-to-end test, sign in, select an organization, import and map three files, run reconciliation, inspect evidence, investigate, review and export. Repeat with a provider outage and a failed job. Verify identical deterministic amounts and evidence for the same snapshot. Repeat denied requests as a foreign user. Retain sanitized results per [the evidence template](evidence/TEMPLATE.md).

See the [canonical dictionary](DATA_DICTIONARY.md) and [worked examples](WORKED_EXAMPLES.md) for T02.2. Access roles, session mechanism, job transitions and interface contracts remain design decisions. Validate configurable upload limits before adoption. Require documented retention and backup periods before verifying deletion. Absence of these inputs cannot count as a passing runtime test.
