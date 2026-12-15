# ADR-0006 — Versioned deterministic rules

**Accepted · 2026-12-15 · Project owner.** Use a `RULES_VERSION` constant and an effective-dated fee rate card CSV independent of observed deductions. Store `RULES_VERSION` on every finding and cite the applicable rate row when used. Use `Decimal` for money, deterministic matching and source evidence. Missing or ambiguous rates leave expectations unknown. AI only explains verified results.
