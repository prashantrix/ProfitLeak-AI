# Progress

## December sprint · SYNTHETIC

AGENTS.md v2.0 replaces the historical gates below. Use the D-series tasks for current progress.

| Task | Prerequisite | State | Evidence |
| --- | --- | --- | --- |
| D01 SynthMart India generator and hand-calculated fixture | Approved v2.0 scope | PASS | [16 pytest cases and independent verifier](evidence/D01.md) |
| D02 Engine core, REC-001 and REC-002 | D01 | PASS | [41 tests, demo, scale and single heldout run](evidence/D02.md) |
| D02 Remaining REC-006 and December 20 gate | Core and separate authorization | NOT_STARTED | Retain original cases |

The two-rule core passed its scoped golden comparison. Overcharges and unpaid exposure pending review remain separate. No REC-006 implementation or gate decision yet. Do not tune against heldout.

## Historical progress

| Task | Prerequisite | State | Evidence |
| --- | --- | --- | --- |
| T00.1 Project initialization | None | PASS | [Checks](evidence/T00.1.md) |
| T00.2 Project governance | T00.1 | PASS | [Checks](evidence/T00.2.md) |
| T01.1 Seller workflow research | T00.2 | PASS | [Checks](evidence/T01.1.md) |
| T01.2 Sample provenance and seller interviews | T01.1 | PASS | [Fallback checks](evidence/T01.2.md) |
| T01.3 Scope decision | T01.2 | PASS | [Checks](evidence/T01.3.md) |
| T02.1 Software requirements specification | T01.3 | PASS | [Checks](evidence/T02.1.md) |
| T02.2 Canonical dictionary and worked examples | T02.1 | PASS | [Checks](evidence/T02.2.md) |
| T03.1 System design and architecture decisions | T02.2 | NOT_STARTED | None |

[ADR-0001](decisions/0001-synthetic-mvp.md) records the accepted synthetic scope. Real exports remain unavailable and interviews stand at 0 of 3. T03.1 is next eligible and awaits separate authorization. All later tasks remain NOT_STARTED. See the [ordered backlog](../AGENTS.md#12-ordered-execution-backlog-one-task-per-authorization).
