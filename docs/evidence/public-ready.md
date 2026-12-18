# Public-readiness review

18 December 2026 · Windows · Python 3.11.9 · Base `d036fb7` · Codex local review

## Branches before this PR

`git ls-remote --heads origin` listed 21 branches. All 20 other tips were ancestors of `main`. No branch was deleted. The repository remains private.

| Remote branch | Tip | Merged into main |
| --- | --- | --- |
| `chore/cleanup-placeholders` | `2e75c15` | Yes |
| `develop` | `d28f313` | Yes |
| `docs/adr-duckdb-superseded` | `754a56e` | Yes |
| `docs/architecture-v2` | `210ca70` | Yes |
| `docs/evidence-final` | `c329b5e` | Yes |
| `docs/evidence-models` | `07a9f15` | Yes |
| `feature/canonical-data-dictionary` | `b9cf48f` | Yes |
| `feature/engine-core` | `057d855` | Yes |
| `feature/explain` | `7d194e6` | Yes |
| `feature/export` | `426b1cd` | Yes |
| `feature/mvp-scope` | `2158834` | Yes |
| `feature/project-governance` | `68623b0` | Yes |
| `feature/rec006` | `cc95ba4` | Yes |
| `feature/robustness` | `961410a` | Yes |
| `feature/sample-provenance` | `fa5a6d5` | Yes |
| `feature/seller-workflow-research` | `a7dcd7e` | Yes |
| `feature/software-requirements` | `9bcc596` | Yes |
| `feature/submission-ready` | `0441a99` | Yes |
| `feature/synthetic-data` | `1ab9798` | Yes |
| `feature/ui` | `a4fe966` | Yes |
| `main` | `d036fb7` | Base |

## History scan

The clone was complete. `git rev-list --all` covered 40 commits, including merges. All were reachable from the base. `git ls-tree -rz` and `git cat-file --batch` mapped 3,173 file snapshots to 221 unique blobs across 106 paths, including 101 files at the tip. The scan checked file bytes, names, refs, commit messages and metadata. Both screenshots also received visual review.

- No confirmed credential, populated environment file, private key, employer or client code, real seller record or customer data. The example settings were blank. Reviewed data and screenshots were synthetic.
- No supplied organization or product name, local username or absolute user path matched. D07 line 89 describes a desktop application. D08 lines 10 and 31 describe where temporary work ran.
- No unexpected executable hook found. The skill rules in AGENTS.md and governance are intentional. Other hits were historical layout text, a review reference and a negative test.
- The owner accepted the early author email, tool attribution and session link in commit metadata. All accepted hits remain unchanged. The scan cannot rule out disguised secrets or establish ownership of every line.

## Changes and verification

`git ls-files -ci` with all 13 proposed patterns found zero tracked matches before editing. `git check-ignore --no-index` confirmed all 13 new exclusions for Streamlit secrets, environments, database files, outputs, caches and coverage. Five exception checks passed, including tracked `.streamlit/config.toml`. No tracked file matched the updated exclusions.

The two README source links now use `main`. The release checklist retains the v1.0.0 switch and archive smoke test. Progress now reflects the completed model entry.

One `python -B -m pytest -v -rs --tb=short` run (13:41–13:43 IST) exited 0. 175 passed, 0 failed and one optional live provider check was skipped in 86.13 s. Golden, demo, heldout and heldout2 each passed [the pinned SHA-256 check](../../tests/test_robustness.py#L18-L40) for the complete JSON export. Engine, tests, datasets, pins and workflows were unchanged.
