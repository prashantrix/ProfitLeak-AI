# PR #1 · Local review fixes

17 December 2026 · Python 3.11.9 · Codex self-review · [Review](https://github.com/prashantrix/ProfitLeak-AI/pull/1#issuecomment-7797686269)

| Finding | Commit | Verification |
| --- | --- | --- |
| 1. Public provider access | `d928013` | `test_public_mode_blocks_provider_on_repeated_requests` and `test_public_reruns_are_offline` check both credentials, repeated runs and zero calls. |
| 2. Inherited public flag | `ccc1029` | Full suite with parent flag set to 1 and again unset at `5d4edc7`. Both passed 148 tests with one optional live test skipped. |
| 3. Release archive links | `5d4edc7` | Checked the exact v1.0.0 backlog entry and unchanged README links. Archive smoke test pending release. |
| 4. Video scope | `bb3370b` | Compared the script-only PASS and OPEN video in [progress](../PROGRESS.md) with [AGENTS.md §12](../../AGENTS.md#12-ordered-execution-backlog-one-task-per-authorization). |
| 5. Hosted weekly status | `:/^docs: separate hosted weekly verification` | Checked distinct PASS and UNVERIFIED rows in [traceability](../TRACEABILITY_MATRIX.md). No hosted weekly result claimed. |

The last commit is identified by its Git subject selector because it introduces this file.
Resolve all five with `git log --oneline 5af55dd..HEAD` on the PR branch.
The full command after each commit is `python -B -m pytest -q -rs --tb=short`.
It includes the four original `test_complete_export_bytes` SHA-256 comparisons.
