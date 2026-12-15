# ADR-0004 — Transient uploads and results

**Accepted · 2026-12-15 · Project owner.** Process uploads in memory or a private temporary directory. Release raw uploads and remove temporary files after every run, including errors. Keep only the current results and required evidence in session memory for viewing and download. Clear them on reset, replacement or session end. Persist no user data by default.
