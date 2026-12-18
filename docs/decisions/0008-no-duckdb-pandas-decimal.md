# ADR-0008 — In-memory reconciliation with pandas and Decimal

**Accepted · 2026-12-18 · Project owner.**

[ADR-0002](0002-single-user-duckdb.md) chose one temporary DuckDB file per run for exact decimal amounts and working tables. The engine uses pandas and Python `Decimal` without DuckDB. It rounds commission with `ROUND_HALF_UP`. Decimal arithmetic meets the precision requirement, all four [regression hashes](../evidence/ADR-0008.md) match their pinned values, and uploads stay in memory. The app neither creates nor saves a database file.
