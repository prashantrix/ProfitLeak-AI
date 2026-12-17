# ProfitLeak AI · Codex evidence pack

**Build with Codex One-Month Challenge** · [Runnable source](../README.md#quick-start) · [Demo script](DEMO_SCRIPT.md) · [D08 verification](evidence/D08.md) · [Draft PR #1](https://github.com/prashantrix/ProfitLeak-AI/pull/1)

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
| Build | Created seeded fixtures, matching rules, evidence views and optional explanations. Paused for the REC-001 expected-net formula and REC-006 verification contract before implementing them. | [Generator](../scripts/generate_synthetic_data.py), [engine](../engine/core.py), [returns](../engine/returns.py), [app](../app.py), [explanations](../engine/explain.py) | Python edits, deterministic financial arithmetic, Streamlit UI and structured provider validation |
| Test | Compared hand-calculated results, tested malformed inputs and replayed four baseline hashes. Exercised local and public modes in a fresh environment. | [Golden fixture](../tests/fixtures/golden/golden.md), [D03](evidence/D03.md), [D04](evidence/D04.md), [AppTest](../tests/test_app.py), [regression](../tests/test_robustness.py) | pytest, AppTest, mock providers, terminal execution and SHA-256 comparison |
| Review | Reviewed diffs, input controls, exposure totals and the publication scan. Paused over an email in Git history. The owner accepted the existing metadata. PR #1 awaits owner review. | [D06 validation](evidence/D06.md), [D08 checks](evidence/D08.md), [review diff](https://github.com/prashantrix/ProfitLeak-AI/pull/1/files) | Git object inspection, security checks, self-review, draft PR preparation and an explicit review handoff |
| Document | Recorded commands, unsuccessful checks and limitations. Used actual evidence IDs and amounts to write a timed walkthrough. | [Progress](PROGRESS.md), [traceability](TRACEABILITY_MATRIX.md), [walkthrough](DEMO_SCRIPT.md), [changelog](CHANGELOG.md) | Documentation editing, UI result inspection, verification records and links to tests |
| Ship | Prepared a runnable Python 3.11 branch for private owner review. No merge, public deployment or contest submission occurred. | [MIT](../LICENSE), [pip requirements](../requirements.txt), [review branch commit](https://github.com/prashantrix/ProfitLeak-AI/commit/a8121e394c615a98cac257ffcd8e4897dc3057be), [PR #1](https://github.com/prashantrix/ProfitLeak-AI/pull/1) | Branch isolation, scoped commits, push and remote verification, pull-request delivery |
| Automate | Added push and PR checks plus scheduled and manual replay of the four fixture hashes. The verification record distinguishes local runs from GitHub execution. | [CI](../.github/workflows/ci.yml), [weekly regression](../.github/workflows/weekly.yml), [successful push run](https://github.com/prashantrix/ProfitLeak-AI/actions/runs/49979880314) | Workflow authoring, action SHA pinning, local command replay and GitHub job inspection |

## Decisions and limits

- **REC-001.** The owner specified proceeds less commission rounded half up and shipping. A missing sale leaves actual and delta unknown. A later credit may appear. See [D02](evidence/D02.md).
- **REC-006.** The owner specified a returned item, a linked refund and a nonempty return ID. The default allowance is ₹20.00 per verified return. Only excess above ₹1.00 is flagged. Unverified debits stay visible outside totals. See [D03](evidence/D03.md).
- **Task IDs.** The owner requested the backlog correction during D06. This was owner direction, separate from the two contract questions. D08 follows the later submission-readiness instructions. The deliverable is a timed script. No recorded video is claimed.
- **Branch boundary.** D08 starts from [main at D06](https://github.com/prashantrix/ProfitLeak-AI/commit/7d194e6a23d80e4de286026ffe4f3104dd9d1519). [D07 Excel export](https://github.com/prashantrix/ProfitLeak-AI/commit/cfdfad42fbf275e06d7a766bf86f21e55c652eda) was verified on a separate branch and remains outside this PR.
- **Publication.** Early commits carry the owner's public email in author and committer metadata. The owner chose to retain that history. Codex set the requested GitHub noreply identity for future commits in this local repository. The owner requested private review before public release. The contest's public-repository requirement remains pending.

## Models used

**Owner to complete before submission.** [Enter exact Codex model names from session records. List any confirmed runtime model separately, with the task and evidence of use. Mock calls do not establish live use.]

## Other tools used

**Owner to complete before submission.** [List other tools actually used and their roles. Include any recording, editing or hosting tools only if used.]
