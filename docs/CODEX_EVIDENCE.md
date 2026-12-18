# ProfitLeak AI · Codex evidence pack

**Build with Codex One-Month Challenge** · [Runnable source](../README.md#quick-start) · [Demo script](DEMO_SCRIPT.md) · [D08 verification](evidence/D08.md) · [Verification record](evidence/evidence-final.md)

Can a balanced bank deposit hide an incorrect item fee? The bundled fictional
dataset gives reviewers a reproducible way to check. In the public-mode run,
the ledger and bank both totalled ₹2,949,560.23. Item checks still found
₹303.32 in potential overcharges. ₹27,056.77 in unpaid exposure remains a
separate question for review. No real seller data or recovery claim is involved.

## Eight lifecycle stages

| Stage | Work and decision record | Artifacts | Codex capabilities used |
| --- | --- | --- | --- |
| Understand | Reviewed public seller material and the lack of authorized exports or completed interviews. The owner approved a fictional INR demonstration. | [Research](research/T01.1.md), [sample gap](research/T01.2.md), [ADR-0001](decisions/0001-synthetic-mvp.md), [commit](https://github.com/prashantrix/ProfitLeak-AI/commit/fa5a6d56653fffd7276cc416026483763ee1db0b) | Repository inspection, evidence review and clarification of assumptions |
| Plan | Read the master instructions before work. The owner simplified the architecture and assigned one task per authorization. The owner subsequently corrected the sprint IDs after the engine and UI work shifted. | [AGENTS.md](../AGENTS.md), [decisions](decisions/README.md), [scope revision](https://github.com/prashantrix/ProfitLeak-AI/commit/210ca703b54092d28e1bba9947b2f1cac98b6022), [ID alignment](https://github.com/prashantrix/ProfitLeak-AI/commit/7d194e6a23d80e4de286026ffe4f3104dd9d1519) | Instruction following, task boundaries, architecture decision records and Git history |
| Build | Created seeded fixtures, matching rules, evidence views and optional explanations. Codex paused for the owner’s REC-001 formula and REC-006 verification contract. D07 added a five-sheet Excel download built in memory from the same run. | [Generator](../scripts/generate_synthetic_data.py), [engine](../engine/core.py), [returns](../engine/returns.py), [app](../app.py), [explanations](../engine/explain.py), [Excel export](../engine/export.py), [D07 commit](https://github.com/prashantrix/ProfitLeak-AI/commit/cfdfad42fbf275e06d7a766bf86f21e55c652eda) | Python and Streamlit development, Decimal arithmetic, structured output validation and OpenPyXL |
| Test | Checked hand-calculated results, malformed inputs, four pinned hashes and both app modes. Reopened D07 workbooks to compare numeric amounts and evidence with the engine and check for formulas and external links. | [Golden fixture](../tests/fixtures/golden/golden.md), [D03](evidence/D03.md), [D04](evidence/D04.md), [AppTest](../tests/test_app.py), [D07 results](evidence/D07.md), [workbook tests](../tests/test_export.py) | pytest, AppTest, mock providers, workbook inspection and SHA-256 comparison |
| Review | Codex reviewed the diffs locally and posted the findings on GitHub. It found five issues in PR #1 and seven in PR #2. Each of the 12 fixes had its own commit and full test run. The GitHub `@codex` request received no response. | [PR #1 local review](https://github.com/prashantrix/ProfitLeak-AI/pull/1#issuecomment-7797686269), [five fixes](evidence/PR1.md), [PR #2 local review](https://github.com/prashantrix/ProfitLeak-AI/pull/2#issuecomment-7797709397), [seven fixes](evidence/PR2.md) | Local diff review, security and financial checks, targeted tests and Git history inspection |
| Document | Recorded verification results and wrote a timed walkthrough using actual finding IDs. PR #3 removed obsolete placeholders and added the roadmap. PR #4 aligned AGENTS.md v2.2 with the engine through ADR-0008. | [Walkthrough](DEMO_SCRIPT.md), [traceability](TRACEABILITY_MATRIX.md), [PR #3](https://github.com/prashantrix/ProfitLeak-AI/pull/3), [cleanup checks](evidence/cleanup-placeholders.md), [PR #4](https://github.com/prashantrix/ProfitLeak-AI/pull/4), [ADR-0008](decisions/0008-no-duckdb-pandas-decimal.md) | Repository search, documentation edits and comparison of the specification with code |
| Ship | Prepared a runnable Python 3.11 app and checked setup in a fresh clone. The submission-readiness and Excel export branches are both merged into `main`. Public release and contest submission remain pending. | [Quick start](../README.md#quick-start), [MIT license](../LICENSE), [requirements](../requirements.txt), [D08 verification](evidence/D08.md), [PR #1](https://github.com/prashantrix/ProfitLeak-AI/pull/1), [PR #2](https://github.com/prashantrix/ProfitLeak-AI/pull/2) | Branch isolation, clean-room setup, pull requests and remote verification |
| Automate | **PASS**. CI checks pushes and pull requests. A manual GitHub run of the weekly workflow on `main` at `4cbcbab` passed the golden, demo, heldout and heldout2 hash checks. | [CI](../.github/workflows/ci.yml), [push run](https://github.com/prashantrix/ProfitLeak-AI/actions/runs/49979880314), [weekly workflow](../.github/workflows/weekly.yml), [manual run 50025644778](https://github.com/prashantrix/ProfitLeak-AI/actions/runs/50025644778), [regression test](../tests/test_robustness.py) | Workflow authoring, action SHA pinning and GitHub job inspection |

## Decisions and limits

- **REC-001.** The owner specified proceeds less commission rounded half up and shipping. A missing sale leaves actual and delta unknown. A later credit may appear. See [D02](evidence/D02.md).
- **REC-006.** The owner specified a returned item, a linked refund and a nonempty return ID. The default allowance is ₹20.00 per verified return. Only excess above ₹1.00 is flagged. Unverified debits stay visible outside totals. See [D03](evidence/D03.md).
- **Task IDs.** The owner requested the backlog correction during D06. The adjusted D08 brief covered [the timed script](DEMO_SCRIPT.md).
- **Release work.** The recorded demo video is **OPEN**. The archive smoke test is **scheduled** for the v1.0.0 tag, along with the README link update. See the [release backlog](PROGRESS.md#release-backlog).
- **Branch boundary.** All feature branches have merged into [main at `3e75305`](https://github.com/prashantrix/ProfitLeak-AI/commit/3e7530526e490f4da87af44efca042c32c00277f). This includes D07 Excel export, D08 submission readiness and all 12 review fixes.
- **Storage.** The specification originally called for a temporary DuckDB file per run under [ADR-0002](decisions/0002-single-user-duckdb.md). The engine met the requirements using pandas and Python Decimal in memory. It never needed DuckDB. [ADR-0008](decisions/0008-no-duckdb-pandas-decimal.md) records that decision in [AGENTS.md v2.2](../AGENTS.md), backed by [dependency, upload and hash checks](evidence/ADR-0008.md).
- **Publication.** Early commits carry the owner's public email in author and committer metadata. The owner chose to retain that history. Codex set the requested GitHub noreply identity for future commits in this local repository. The owner requested private review before public release. The contest's public-repository requirement remains pending.

## Models used

Codex model gpt-6.3-astra, reasoning effort high.

These settings were reported for the current session by Codex session metadata.

## Other tools used

The owner used Claude (Anthropic) to write task prompts and review Codex output between tasks. The owner approved every task.
