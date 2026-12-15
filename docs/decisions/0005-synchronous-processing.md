# ADR-0005 — Synchronous processing

**Accepted · 2026-12-15 · Project owner.** Run import, matching and reporting synchronously in Streamlit with a visible progress indicator. Use no job queue or background worker. A failed run shows a safe error and cannot publish partial results as complete. The user can retry from the inputs.
