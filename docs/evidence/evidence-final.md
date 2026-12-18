# Evidence pack verification

18 December 2026 · Windows · Python 3.11.9 · Base `3e75305` · Codex self-review

- `git rev-parse --is-shallow-repository` returned `false`. `git fetch origin main` and `git log --oneline --first-parent -5` exited 0. PRs #1–#4 are merged. [PR #1](PR1.md) has five review fixes and [PR #2](PR2.md) has seven. Git history shows one commit per fix. Both GitHub comments identify the reviews as local.
- GitHub reported **PASS** for [weekly run 50025644778](https://github.com/prashantrix/ProfitLeak-AI/actions/runs/50025644778). It ran via `workflow_dispatch` on `main` at `4cbcbab`. The regression job and four-fixture hash step succeeded. The comparison with `3e75305` found only the removed synthetic directory marker under the dataset paths. The workflow, engine, fixtures and pins were unchanged.
- One local run of `python -B -m pytest -q -rs --tb=short` (13:09–13:12 IST) exited 0 with 175 passed, 0 failed and one optional live provider test skipped in 211.17 s. The suite includes golden, demo, heldout and heldout2 hash checks.

Changes cover the [evidence pack](../CODEX_EVIDENCE.md), [traceability matrix](../TRACEABILITY_MATRIX.md) and this record. The video is OPEN and the v1.0.0 archive smoke test is scheduled.

18 December 2026 · Recorded the current session’s model and reasoning effort in the evidence pack.
