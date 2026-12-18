# Architecture decisions

Use the [template](TEMPLATE.md) and [change-control process](../GOVERNANCE.md#change-control) for new decisions.

| ADR | Decision | State | Date |
| --- | --- | --- | --- |
| [0001](0001-synthetic-mvp.md) | Use one synthetic INR format for the MVP | Partially superseded | 2026-12-15 |
| [0002](0002-single-user-duckdb.md) | Single-user DuckDB file | Superseded by [ADR-0008](0008-no-duckdb-pandas-decimal.md) | 2026-12-15 |
| [0003](0003-account-free-access.md) | Account-free access | Accepted | 2026-12-15 |
| [0004](0004-transient-uploads.md) | Transient uploads and results | Accepted | 2026-12-15 |
| [0005](0005-synchronous-processing.md) | Synchronous processing | Accepted | 2026-12-15 |
| [0006](0006-versioned-financial-rules.md) | Versioned deterministic rules | Accepted | 2026-12-15 |
| [0007](0007-submission-readiness.md) | CI, regression schedule, public demo mode and pull-request review | Accepted | 2026-12-17 |
| [0008](0008-no-duckdb-pandas-decimal.md) | In-memory reconciliation with pandas and Decimal | Accepted | 2026-12-18 |

ADR-0001 still defines the synthetic INR scope. ADR-0003 through ADR-0008 and the [revised master plan](../../AGENTS.md) replace its conflicting architecture, P0 gates and delivery commitments.
