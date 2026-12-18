# Project governance

[AGENTS.md](../AGENTS.md) owns the scope, stack, gates and backlog. [Progress](PROGRESS.md) identifies the next task. The [traceability matrix](TRACEABILITY_MATRIX.md) connects each verified requirement to a test and its evidence.

## Inventory at T00.1

On 2026-12-15, `main` and `develop` pointed to `d28f313`. The clean tree contained exactly 13 tracked files, including five directory markers removed later. The table lists the eight original documents and configuration files.

| Area | Files | Verified scope |
| --- | --- | --- |
| Root | AGENTS.md, README.md, .gitignore, .env.example | Specification, navigation, exclusions and empty settings |
| Records | docs/PROGRESS.md, docs/RISK_REGISTER.md, docs/TRACEABILITY_MATRIX.md, docs/evidence/T00.1.md | Initialization only |

The [recheck](evidence/T00.2.md) found no application, migrations, data fixtures, dependency manifests, CI, automated application tests or accepted ADRs. No marketplace support, financial result or security guarantee follows from initialization.

## Current working directories

| Area | Paths | Contents |
| --- | --- | --- |
| Application and tests | `app.py`, `engine/`, `tests/` | Streamlit interface, reconciliation logic and verification |
| Synthetic data and tools | `datasets/synthetic/`, `scripts/` | Reviewed fixtures and scripts for generation, verification, evaluation and benchmarking |

## One task at a time

Use Caveman for project work. For coding tasks also use ECC and Ponytail. Use the Find Skills Package only when no available skill fits the task. Skill discovery does not authorize installation.

1. Read the specification, progress, relevant decisions, risks and prior evidence. Inspect Git and rerun the prerequisite checks against the relevant revision. Record any differences. A failed or unverified prerequisite blocks dependent work.
2. State the authorized task, owner, acceptance criteria, affected files, dependencies and risks. Branch from verified `develop` into `feature/<task>` or `fix/<issue>`. Preserve unrelated work.
3. Make the smallest change and test it. Record actual results using the [evidence template](evidence/TEMPLATE.md). Review the diff for financial impact and sensitive content. Keep customer records and credentials out of Git and synced folders. Only allow reviewed synthetic or explicitly approved non-sensitive datasets.
4. Update progress, traceability and affected risks. Use NOT_STARTED before work, IN_PROGRESS during work, BLOCKED for an unmet dependency and UNVERIFIED for missing proof. PASS needs evidence for every criterion. A failed check stays visible even after a successful retry.
5. With authorization, commit and push the verified task branch. The project owner reviews evidence and the diff before merging into `develop`. Reserve `main` for verified releases under section 14. Stop for the next authorization. A task pass does not approve a merge or release.

## Change control

The proposer records the reason, alternatives, affected requirements, risks, tests and rollback plan. For architecture or financial rule decisions, copy the [ADR template](decisions/TEMPLATE.md) to `docs/decisions/NNNN-short-title.md` using the next unused number. The owner records acceptance or rejection with date and rationale. Obtain explicit user approval before material scope or stack changes. Preserve accepted decisions and link a superseding ADR for later changes.

Version parsers and effective-dated rules with provenance. Preserve old run snapshots and test changed rules against retained fixtures. Review exact decimal calculations, coverage, allocation and overlapping impact before accepting changed totals. Use migrations for schema changes, versioned API contracts and reviewed lockfile diffs. Recheck tenant access, evidence visibility and deletion whenever affected.

Record approved changes in the [changelog](CHANGELOG.md). Update linked tests, evidence and the [risk register](RISK_REGISTER.md). If verification fails, withhold the merge, record the failure and either correct and retest within scope or document the blocker. For a released regression, seek approval for a reviewed revert or tested recovery plan and verify the restored state.
