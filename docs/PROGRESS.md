# Progress

## December sprint · SYNTHETIC

AGENTS.md v2.1 replaces the historical gates below. Use the D-series tasks for current progress.

| Task | Prerequisite | State | Evidence |
| --- | --- | --- | --- |
| D01 SynthMart India generator and hand-calculated fixture | Approved v2.0 scope | PASS | [16 pytest cases and independent verifier](evidence/D01.md) |
| D02 Engine core, REC-001 and REC-002 | D01 | PASS | [41 tests, demo, scale and single heldout run](evidence/D02.md) |
| D03 REC-006, three-rule totals and heldout2 | D02 core | PASS | [Full golden comparison, 74 tests and single fresh evaluation](evidence/D03.md) |
| D04 Input robustness and benchmark variance | D03 engine | PASS | [Perturbations, four export hashes and five benchmark samples](evidence/D04.md) |
| D05 Streamlit UI and evidence viewer | D04 validation | PASS | [120 tests, browser checks and screenshots](evidence/D05.md) |
| D06 Explanations and offline fallback | D05 | PASS | [144 passed, 1 conditional live test skipped](evidence/D06.md) · Dec 24–25 |
| D07 Excel export | D06 | PASS | [160 passed, 1 conditional live test skipped](evidence/D07.md) · Dec 24–25 |
| D08 Owner-approved readiness brief (script only) | D07 verified separately | PASS | [Clean-room checks and review package](evidence/D08.md) · Dec 26 |
| D09 Buffer | D08 | NOT_STARTED | Dec 27 |
| D10 Submit | D09 and explicit submission approval | NOT_STARTED | Dec 28 |

### Release backlog

- [ ] At release time, move the README source and ZIP links from `main` to the `v1.0.0` tag and smoke-test that archive.

### Sprint notes

D07 adds [in-memory Excel downloads](../README.md#download-an-excel-report) for the current run.
Reopened golden and demo amounts matched the engine. All four export hashes stayed unchanged.

D08 follows the owner's submission-readiness brief. [PR #1](https://github.com/prashantrix/ProfitLeak-AI/pull/1)
was reviewed and merged. The repository remains private. The [evidence pack](CODEX_EVIDENCE.md)
records the model and reasoning effort reported for the current session.
D08 PASS covers the owner-approved readiness brief and [timed script](DEMO_SCRIPT.md).
The recorded demo video listed in [AGENTS.md §12, D08](../AGENTS.md#12-ordered-execution-backlog-one-task-per-authorization)
remains **OPEN**. No public release or submission is claimed.

D06 adds rule-based guidance for all three rules and optional, click-only AI review.
Offline validation and mocked SDK checks passed. Live provider behavior is unverified
because the key and model were absent. See [local configuration](../README.md#configure-optional-explanations-locally).

D05 delivers the local, in-memory CSV review workflow. See [Run the app](../README.md#run-the-app).
Demo and upload results use the unchanged three-rule engine.

The D04 loader rejects invalid financial formats before reconciliation and
exposes blocking errors as a list. The four original exports retain their exact
bytes. No detector, UI, AI or Excel changes. D04 used historical held-out files
only to compare output hashes, without tuning or fresh accuracy claims.

All three rules passed the full golden comparison on December 16, ahead of the December 20
gate. Keep all three on current evidence. No scope cut triggered. Keep REC-002 and REC-006
overcharges separate from REC-001 unpaid exposure pending review. Both heldout and heldout2
have been used. Do not tune against either.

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
