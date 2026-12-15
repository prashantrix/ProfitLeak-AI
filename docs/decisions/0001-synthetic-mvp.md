# ADR-0001 — Use one synthetic INR format for the MVP

- State — Accepted
- Date — 2026-12-15
- Decision owner — Project owner
- Scope — T01.3, FR-001 through FR-018, risks R02, R04, R06 and R07
- Related decisions — First decision in this project

## Context

[Sample research](../research/T01.2.md) found no authorized order, settlement or bank exports and no completed seller interviews. Public fee descriptions cannot establish seller-specific obligations. The demo needs repeatable inputs with known outcomes and a clear boundary around what those outcomes prove.

## Alternatives

| Option | Benefit | Limitation |
| --- | --- | --- |
| Synthetic canonical format | Known inputs, controlled exceptions and reproducible evidence | Real formats and demand remain untested |
| Amazon India adapter | Could represent a real seller workflow | Missing exports, contract terms and independently verified fee inputs |
| Wait for seller access | Could ground the demo in observed cases | No confirmed access date and no reproducible case today |

## Decision

Freeze the MVP on one synthetic INR format with three inputs per run. Orders, settlement entries and bank transactions each support CSV and XLSX. Use fictional identifiers. Label the dataset, dashboard, investigation and workbook as synthetic. Keep the [technology baseline and all P0 gates](../../AGENTS.md) unchanged.

| Included | Boundary |
| --- | --- |
| FR-001–FR-007 | Organization-scoped authentication and authorization, safe import validation, confirmed mapping, normalization, quarantine and source-row conservation |
| FR-008–FR-012 | Deterministic run snapshots, item-to-ledger matching, separate payout-to-bank matching, three core rules and authorized evidence for every finding |
| FR-013–FR-015 | Restricted read-only AI investigation, validated observations, human review, dashboard and Excel export tied to the same snapshot |
| FR-017–FR-018 | Audit history, authorized deletion including affected derivatives, documented retention and backup expiry |

### Fee rules and financial boundaries

No real fee schedule is approved for computation. Use versioned, effective-dated fictional rules independent of observed deductions. Pin inputs, coverage, rule versions, rounding and tolerance to the run. Compute money with exact decimals. Missing rules or required inputs leave expected net unknown and prevent a confirmed excessive-fee claim.

| Core rule | Evidence for a candidate | Control to demonstrate |
| --- | --- | --- |
| REC-001 missing settlement | Eligible order past its due window and a bounded absence query over complete coverage | Pending or incomplete coverage cannot prove absence |
| REC-002 underpayment | Supported expected net minus actual net exceeds tolerance | Unknown expectations stay unresolved. Overpayments never increase losses. |
| REC-006 duplicate return deduction | Distinct debits exceed the allowance for one verified return event | Repeated extracts and legitimate partial returns do not prove duplicate charges |

Use trusted references and conserve allocations. A balanced bank payout cannot establish fee correctness. Count overlapping impact once or exclude ambiguous impact. Keep potential discrepancies, confirmed discrepancies and documented receipts separate.

### Exclusions

Defer FR-016 and other P1 features including recovery recommendations, dispute drafts, conversational assistance and richer filters. REC-003–005 and REC-007–010 are outside the initial detector set. Timing and overpayment controls still apply.

Exclude real seller data, marketplace adapters and live APIs, multi-marketplace support, Tally/ERP/GST reconciliation, OCR/PDF, billing, payments, collections, autonomous changes, external submissions, forecasting and enterprise integrations. Make no claims of verified marketplace compatibility, real recovery, real-world accuracy, customer demand or production readiness.

## Three-minute demo goals

| Seconds | What the audience should see |
| ---: | --- |
| 25 | Explain the payout investigation problem and disclose synthetic data. |
| 20 | Upload all three files and confirm mapping. |
| 25 | Run deterministic reconciliation and check coverage and totals. |
| 25 | Contrast the three candidate findings with a legitimate control case. |
| 35 | Ask AI to explain a finding. Separate validated observations from hypotheses. |
| 25 | Trace source rows or bounded absence, calculation and rule version. |
| 15 | Export an Excel report matching the displayed snapshot. |
| 10 | Present the business model as an unvalidated hypothesis. |

If AI is unavailable, show deterministic findings, evidence and export without inventing an explanation. These are future demonstration targets. No run, accuracy score or timing result exists yet.

## Consequences

This choice permits repeatable tests but leaves real parser compatibility and seller value open. Keep actual customer records outside the demo. Revisit through a superseding ADR after authorized exports, coverage and applicable rules are reviewed. Preserve historical snapshots and fixture versions. This decision requires no data migration.

## Evidence and approval

The project owner explicitly approved the synthetic MVP scope on 2026-12-15. The choice keeps the original P0 gates while avoiding unsupported seller assumptions. See [scope verification](../evidence/T01.3.md) and [risks](../RISK_REGISTER.md). Acceptance covers scope only.
