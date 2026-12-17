# Architecture decisions

Use the [template](TEMPLATE.md) and [change-control process](../GOVERNANCE.md#change-control) for new decisions.

| ADR | Decision | State | Date |
| --- | --- | --- | --- |
| [0001](0001-synthetic-mvp.md) | Use one synthetic INR format for the MVP | Partially superseded | 2026-12-15 |
| [0002](0002-single-user-duckdb.md) | Single-user DuckDB file | Accepted | 2026-12-15 |
| [0003](0003-account-free-access.md) | Account-free access | Accepted | 2026-12-15 |
| [0004](0004-transient-uploads.md) | Transient uploads and results | Accepted | 2026-12-15 |
| [0005](0005-synchronous-processing.md) | Synchronous processing | Accepted | 2026-12-15 |
| [0006](0006-versioned-financial-rules.md) | Versioned deterministic rules | Accepted | 2026-12-15 |
| [0007](0007-submission-readiness.md) | CI, regression schedule, public demo mode and pull-request review | Accepted | 2026-12-17 |

ADR-0001 still defines the synthetic INR scope. ADR-0002 through ADR-0006 and the [revised master plan](../../AGENTS.md) replace its conflicting architecture, P0 gates and delivery commitments.
