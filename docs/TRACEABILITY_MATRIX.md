# Traceability

## December sprint · SYNTHETIC

| Requirement | Design | Task | Test | Evidence | Status |
| --- | --- | --- | --- | --- | --- |
| Reproducible seed, schema, counts and heldout warning | [Generator](../scripts/generate_synthetic_data.py) | D01 | test_published_and_reproducible, test_seed | [Checks](evidence/D01.md) | PASS |
| Independent REC-001, REC-002, REC-006 and controls | [Verifier](../scripts/verify_synthetic_data.py) | D01 | Recompute labels and reject mutated inputs and labels | [Checks](evidence/D01.md) | PASS |
| Exact amounts and payout conservation | [pytest](../tests/test_synthetic_data.py) | D01 | test_payouts_and_amounts, test_no_float | [Checks](evidence/D01.md) | PASS |
| Hand-calculated 12 items and bank controls | [Golden calculations](../tests/fixtures/golden/golden.md) | D01 | test_golden | [Checks](evidence/D01.md) | PASS |
| 10,000-order CLI generation | [Generator](../scripts/generate_synthetic_data.py) | D01 | test_scale | [Checks](evidence/D01.md) | PASS |
| Canonical CSV validation, replay and conflict accounting | [Inputs](../engine/inputs.py) | D02 | test_quarantine, test_corrupt, test_conflict, test_incomplete_export | [Counts](evidence/D02.md) | PASS |
| REC-001 delivered only, bounded absence and unpaid exposure | [Engine](../engine/core.py) | D02 | test_golden, test_lifecycle, test_timing, test_coverage | [Checks](evidence/D02.md) | PASS |
| REC-002 independent commission and shipping, overpayment excluded | [Engine](../engine/core.py) | D02 | test_rounding, test_tolerance, test_rate_switch_and_gap, test_separate_shipping | [Checks](evidence/D02.md) | PASS |
| Signed bank controls, idempotence and detection accuracy | [Evaluator](../scripts/evaluate_engine.py) | D02 | test_golden, test_bank_reference, test_demo_rerun, demo, scale and heldout | [Results](evidence/D02.md) | PASS |
| FR-010 / AC-010A–D verified return, tolerance, replay, unverified debit evidence and overlap | [Returns](../engine/returns.py) | D03 | test_return_boundaries, test_repeated_debit, test_unverified_returns, test_return_config_full_and_overlap | [Checks](evidence/D03.md) | PASS |
| Exact three-rule golden results, separate totals, demo and fresh heldout2 | [Evaluator](../scripts/evaluate_engine.py) | D03 | test_golden, test_demo_labels_and_controls, test_demo_rerun and final heldout2 evaluation | [Evaluation](evidence/D03.md) | PASS |
| CSV loading, strict validation messages, whitespace, unmatched keys and source lineage | [Policy](DATA_DICTIONARY.md#current-synthetic-1-csv-loading-policy) | D04 | [Perturbation suite](../tests/test_robustness.py), test_invalid_value_blocks_run, test_quarantine | [Outcomes](evidence/D04.md) | PASS |
| Exact export regression and 10,000-order variance | [Benchmark](../scripts/benchmark_engine.py) | D04 | test_complete_export_bytes and five fresh processes | [Measurements](evidence/D04.md) | PASS |
| Four CSVs, validation, safe failures and in-memory session lifecycle | [Streamlit app](../app.py) | D05 | test_incomplete_corrupt_and_no_stale_result, test_engine_failure_is_safe, test_no_run_files, test_valid_zero_findings_and_new_upload | [UI checks](evidence/D05.md) | PASS |
| Candidate totals, controls, sort, evidence, absence query and excluded debits | [AppTest suite](../tests/test_app.py) | D05 | test_demo_exact_totals_and_explicit_run, test_evidence, test_numeric_sort_and_controls, test_unverified_debit_rows, test_settings_and_filters | [Results and screenshots](evidence/D05.md) | PASS |
| Three offline templates, verified references, protected amounts and unchanged exports | [Explanations](../engine/explain.py) | D06 | test_every_finding_offline_and_assisted_preserve_engine, test_complete_export_bytes | [Integrity checks](evidence/D06.md) | PASS |
| Minimal payload, strict validation, missing configuration, timeout and safe rejection | [Provider tests](../tests/test_explain.py) | D06 | test_minimized_request_and_sdk_options, test_missing_config, test_reject, test_safe_failure, test_incomplete_evidence_stays_offline | [Mock results](evidence/D06.md) | PASS |
| Single selector, expanded fields, explicit request, session cache and reset | [Streamlit](../app.py) | D06 | test_offline_guidance_and_full_rows, test_explanation_click_cache_and_reset | [AppTest](evidence/D06.md) | PASS |
| Optional live synthetic request | [Local configuration](../README.md#configure-optional-explanations-locally) | D06 | test_live_synthetic | [No key or model configured](evidence/D06.md) | UNVERIFIED |
| Five-sheet report, numeric INR amounts, evidence and control totals | [Excel export](../engine/export.py) | D07 | test_reopened_report, test_excluded_debits, test_zero_findings, test_large_decimal_numeric_xml, test_complete_export_bytes | [Reopened reports](evidence/D07.md) | PASS |
| Inert workbook, unmatched entries, repeatability and memory-only generation | [Workbook tests](../tests/test_export.py) | D07 | test_all_text_cells, test_uploaded_text_unmatched_entry_and_missing_credit, test_repeat_memory_only | [Package checks](evidence/D07.md) | PASS |
| Deferred download and current-session explanation selection | [Streamlit](../app.py) | D07 | test_deferred_download_and_session_guidance, test_wrong_evidence_hash_cannot_supply_guidance | [AppTest](evidence/D07.md) | PASS |
| Local and public demo modes, clear earlier upload on switch | [App](../app.py) | D08 | test_demo_modes | [Clean-room results](evidence/D08.md) | PASS |
| Python 3.11 CI and local regression | [ADR-0007](decisions/0007-submission-readiness.md) | D08 | Full suite on push and PR, local test_complete_export_bytes for four datasets | [Verification](evidence/D08.md) | PASS |
| Hosted weekly regression | [GitHub workflow](../.github/workflows/weekly.yml) | D08 | Manual dispatch on `main` at `4cbcbab` passed test_complete_export_bytes for golden, demo, heldout and heldout2 | [GitHub run 50025644778](https://github.com/prashantrix/ProfitLeak-AI/actions/runs/50025644778) | PASS |
| Runnable setup, decision history and timed example | [Evidence pack](CODEX_EVIDENCE.md) | D08 | Fresh clone and public AppTest walkthrough | [Script](DEMO_SCRIPT.md) | PASS |

All three rules met the golden condition before December 20.

## Historical traceability

| Requirement | Design reference | Task | Test | Evidence | Status |
| --- | --- | --- | --- | --- | --- |
| Preserve workspace and initialize Git without application code | AGENTS.md §§1, 4, 12 | T00.1 | A original hash, B layout, D Git inventory | [Checks](evidence/T00.1.md) | PASS |
| Exclude sensitive files and provide empty settings | AGENTS.md §§4, 10 | T00.1 | C ignore rules and placeholder values | [Checks](evidence/T00.1.md) | PASS |
| Ground status in inspected work | [Inventory](GOVERNANCE.md#inventory-at-t001) | T00.2 | G1 prerequisite and G4 records | [Checks](evidence/T00.2.md) | PASS |
| Document risks and change control | [Change control](GOVERNANCE.md#change-control) | T00.2 | G2 review and G5 exclusions | [Checks](evidence/T00.2.md) | PASS |
| Supply reusable decision and verification records | AGENTS.md §§11, 13 | T00.2 | G3 templates | [Checks](evidence/T00.2.md) | PASS |
| Define segment and interview questions | [Interview guide](research/T01.1-interview.md) | T01.1 | R1 screening and questions | [Checks](evidence/T01.1.md) | PASS |
| Separate workflow and competitor evidence from hypotheses | [Feasibility](research/T01.1.md) | T01.1 | R2 sources, R3 safeguards, R4 links | [Checks](evidence/T01.1.md) | PASS |
| Record unavailable inputs and rule limitations | [Provenance](research/T01.2.md) | T01.2 | P1 inventory and P2 sources | [Checks](evidence/T01.2.md) | PASS |
| Scope synthetic fallback | [Coverage](research/T01.2.md#proposed-synthetic-fallback) | T01.2 | P3 cases and P4 records | [Checks](evidence/T01.2.md) | PASS |
| Accept one format and freeze P0 scope | [ADR-0001](decisions/0001-synthetic-mvp.md#decision) | T01.3 | S1 approval and S2 boundaries | [Checks](evidence/T01.3.md) | PASS |
| Define fee availability, unsupported claims and demo goals | [Rule boundaries](decisions/0001-synthetic-mvp.md#fee-rules-and-financial-boundaries) | T01.3 | S3 financial review, S4 timing and S5 records | [Checks](evidence/T01.3.md) | PASS |
| Specify testable P0 criteria and release targets | [SRS](SRS.md) | T02.1 | Q1 scope, Q2 cases, Q3 mapping, Q4 targets, Q5 records | [Checks](evidence/T02.1.md) | PASS |
| Define signed INR amounts, identities, dates and unknowns for FR-002–FR-012 | [Dictionary](DATA_DICTIONARY.md) | T02.2 | D1 fields and D4 deadlines | [Checks](evidence/T02.2.md) | PASS |
| Demonstrate item and payout reconciliation for FR-008–FR-014 | [Examples](WORKED_EXAMPLES.md) | T02.2 | D2 items, D3 payouts, D5 precision, D6 records | [Checks](evidence/T02.2.md) | PASS |

## Product acceptance coverage

Each row points to planned checks in the [SRS](SRS.md). Implementation status is independent of the T02.1 documentation gate. Record actual test evidence as each delivery task completes.

| Requirement | Priority | Planned delivery or verification | Checks | Runtime evidence | Implementation |
| --- | --- | --- | --- | --- | --- |
| [FR-001](SRS.md#fr-001--authentication-and-organization-membership-p0) | P0 | T06.2, T06.3, T10.1 | AC-001A, AC-001B | NOT RUN | NOT_STARTED |
| [FR-002](SRS.md#fr-002--import-orders-p0) | P0 | T07.2, T07.4 | AC-002A, AC-002B | NOT RUN | NOT_STARTED |
| [FR-003](SRS.md#fr-003--import-settlement-entries-p0) | P0 | T07.2, T07.4 | AC-003A, AC-003B | NOT RUN | NOT_STARTED |
| [FR-004](SRS.md#fr-004--import-bank-transactions-p0) | P0 | T07.2, T07.4 | AC-004A, AC-004B | NOT RUN | NOT_STARTED |
| [FR-005](SRS.md#fr-005--validate-uploads-p0) | P0 | T07.1, T07.2, T12.2 | AC-005A, AC-005B | NOT RUN | NOT_STARTED |
| [FR-006](SRS.md#fr-006--map-columns-p0) | P0 | T07.3, T10.2 | AC-006A, AC-006B | NOT RUN | NOT_STARTED |
| [FR-007](SRS.md#fr-007--normalize-records-p0) | P0 | T07.4 | AC-007A, AC-007B | NOT RUN | NOT_STARTED |
| [FR-008](SRS.md#fr-008--reconcile-transactions-p0) | P0 | T08.2, T08.3, T08.4, T08.7 | AC-008A, AC-008B | NOT RUN | NOT_STARTED |
| [FR-009](SRS.md#fr-009--detect-missing-settlements-p0) | P0 | T08.6 | AC-009A, AC-009B | NOT RUN | NOT_STARTED |
| [FR-010](SRS.md#fr-010--detect-duplicate-deductions-p0) | P0 | T08.6, T08.7 | AC-010A, AC-010B | NOT RUN | NOT_STARTED |
| [FR-011](SRS.md#fr-011--detect-amount-discrepancies-p0) | P0 | T08.5, T08.6 | AC-011A, AC-011B | NOT RUN | NOT_STARTED |
| [FR-012](SRS.md#fr-012--evidence-lineage-p0) | P0 | T08.7, T10.4 | AC-012A, AC-012B | NOT RUN | NOT_STARTED |
| [FR-013](SRS.md#fr-013--ai-investigation-p0) | P0 | T09.1, T09.2, T09.3, T10.5 | AC-013A, AC-013B | NOT RUN | NOT_STARTED |
| [FR-014](SRS.md#fr-014--dashboard-p0) | P0 | T10.3 | AC-014A, AC-014B | NOT RUN | NOT_STARTED |
| [FR-015](SRS.md#fr-015--excel-export-p0) | P0 | T11.1 | AC-015A, AC-015B | NOT RUN | NOT_STARTED |
| [FR-016](SRS.md#fr-016--recovery-recommendations-and-drafts-p1-deferred) | P1 deferred | T11.3 | AC-016A, AC-016B | NOT RUN | NOT_STARTED |
| [FR-017](SRS.md#fr-017--audit-history-p0) | P0 | T05.4, T06.3, T08.7, T11.2 | AC-017A, AC-017B | NOT RUN | NOT_STARTED |
| [FR-018](SRS.md#fr-018--data-deletion-p0) | P0 | T11.2 | AC-018A, AC-018B | NOT RUN | NOT_STARTED |
| [NFR-001](SRS.md#nonfunctional-acceptance-targets) | Release target | T08.7, T12.1 | Financial integrity | NOT RUN | NOT_STARTED |
| [NFR-002](SRS.md#nonfunctional-acceptance-targets) | Release target | T08.8 | Detection quality | NOT RUN | NOT_STARTED |
| [NFR-003](SRS.md#nonfunctional-acceptance-targets) | Release target | T08.8, T12.3 | Performance | NOT RUN | NOT_STARTED |
| [NFR-004](SRS.md#nonfunctional-acceptance-targets) | Release target | T12.2 | Security and privacy | NOT RUN | NOT_STARTED |
| [NFR-005](SRS.md#nonfunctional-acceptance-targets) | Release target | T12.3 | Usability and accessibility | NOT RUN | NOT_STARTED |
| [NFR-006](SRS.md#nonfunctional-acceptance-targets) | Release target | T12.1, T13.3 | Reliability and recovery | NOT RUN | NOT_STARTED |
