# PR #2 · Local review fixes

17 December 2026 · Python 3.11.9 · Codex self-review · [Review](https://github.com/prashantrix/ProfitLeak-AI/pull/2#issuecomment-7797709397)

| Finding | Commit | Verification in [test_export.py](../../tests/test_export.py) |
| --- | --- | --- |
| 1. Incomplete coverage | `db58155` | `test_incomplete_absence_withholds_exposure` checks two INSUFFICIENT items, the quarantine reason and “not determined”. |
| 2. Item records | `c1a156e` | `test_all_item_controls_and_links` compares all item statuses, known amounts and entry links, including matched G07. |
| 3. Monetary precision | `ba235e8` | `test_excel_precision_boundary` reads back 9999999999999.99 and blocks 999999999999999.99. `test_unsafe_aggregate_blocks_export` checks sums. |
| 4. Evidence size | `25bdc22` | `test_many_returns_are_scoped_before_cell_creation` checks 2,175 links for 725 returns. `test_sheet_limit_includes_header_and_blocks_before_cells` checks the 1,048,576-row cap. |
| 5. Signed exclusions | `41f3113` | `test_unverified_signed_evidence` checks credit-only and mixed cases, signed rows, case ID, reason and unchanged candidate totals. |
| 6. Bank links | `3a83b20` | `test_split_payout_transaction_links` compares all 4,096 IDs with one payout total. |
| 7. Identifier collisions | `:/^fix: escape workbook identifiers reversibly` | `test_reversible_identifiers_through_csv` checks distinct formula-like and control-escape pairs through XLSX readback and inspects the package. |

The last commit is identified by its Git subject selector because it introduces this file.
Resolve all seven with `git log --oneline cfdfad4..HEAD` on the PR branch.
The full command after each commit is `python -B -m pytest -q -rs --tb=short`.
It includes the four original `test_complete_export_bytes` SHA-256 comparisons and [UI checks](../../tests/test_app.py) for blocked downloads.
