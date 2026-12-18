# Repository cleanup · PASS

18 December 2026, 12:33–12:35 IST · Windows · Python 3.11.9 · pytest 9.2.0 · Codex self-review
Base `4cbcbab` on main, tested in the cleanup worktree. Synthetic inputs only.

## Inventory and references

Before deletion, `git grep -InEi 'backend|frontend|database|\.gitkeep|reserved director|reserve space|placeholder folder' -- .` returned 19 lines (exit 0). A second scan covered scripts and synthetic data paths. README and governance described reserved folders. T00.1 and T00.2 used old paths in example checks. Updated all four and linked the original checks. Other hits described architecture, settings, historical observations or files still in use.

Removed five markers. The three empty directories disappeared. All 18 synthetic files and four Python scripts remain. The follow-up path and reservation search found no stale references (exit 1). Both updated `git check-ignore` probes exited 0. No changes to application code, tests, data contents, workflows or pinned hashes.

## Verification

| Command | Exit | Result |
| --- | --- | --- |
| `python -B -m pytest -q -rs --tb=short` | 0 | 175 passed, 0 failed, 1 optional live provider test skipped in 132.15 s |
| `python -B -m pytest -v -q tests/test_robustness.py::test_complete_export_bytes` | 0 | 4 passed in 2.22 s |

Each complete JSON export matched its [pinned SHA-256](../../tests/test_robustness.py#L18-L23).

| Fixture | SHA-256 |
| --- | --- |
| golden | `04a7d37064b3f0063cd5a76a4a855771fb39d4873c5e3642c2211140007acb89` |
| demo | `62119e37a3033294e65a149ad2b1b71021eae5473e4666b816c0f9619d8e8247` |
| heldout | `240f7a99953c477436d84ce7e79c3d51ef912a8a24f565609d0d10879b5a6258` |
| heldout2 | `2e60e2a0f0c8d910a12940ed1922da89f6c0dee17479cf74b10dffeebdaad9b8` |
