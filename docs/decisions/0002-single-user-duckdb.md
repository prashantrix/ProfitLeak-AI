# ADR-0002 — Single-user DuckDB file

**Superseded by [ADR-0008](0008-no-duckdb-pandas-decimal.md) on 2026-12-18.**

**Accepted · 2026-12-15 · Project owner.** Use one temporary DuckDB file per run for one user. No tenancy, `organization_id` or membership checks. This keeps local joins simple and avoids a database service. Close and remove the file and its temporary side files when processing ends.
