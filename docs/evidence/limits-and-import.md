# README import and limits review

2026-12-18 15:05 IST · Windows · Python 3.11.9 · base `81ac1a7` · reviewer Codex

- **Headers and limits — PASS.** An in-memory `python -B -` check (exit 0) built the four README headers from [COLUMNS](../../engine/inputs.py) and matched each to its [demo CSV](../../datasets/synthetic/demo/). All four parsed. With synthetic bank records, `parse` accepted 100,000 data rows and 20 MiB in separate checks. It rejected 100,001 rows, 20 MiB plus one byte, an embedded newline and USD. See [D04](D04.md) for reordered and extra columns.
- **Scope — PASS.** Checked [local uploads](../../app.py) against [D05](D05.md) and [public mode](D08.md). The [engine](../../engine/core.py) selects commission and shipping by category and delivery date from the supplied card. [D02](D02.md) covers synthetic inputs only. No real marketplace import or column mapping was found. Larger files and mapping remain roadmap items. The size checks establish parser limits only.
- **Regression — PASS.** One `python -B -m pytest -v -rs --tb=short` run exited 0 in 99.15 s. 176 passed, 0 failed, 1 optional live provider test skipped (no opt-in). Golden, demo, heldout and heldout2 exports matched their pinned hashes.
