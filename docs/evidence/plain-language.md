# Plain-language settlement review

18 December 2026 · Windows · Python 3.11.9 · Base `f9dcfaf` · Codex self-review

## First screen

Same fictional demo, public mode, Chrome 159 at 1512 × 1060. No uploads or provider calls.

| Before | After |
| --- | --- |
| ![Original introduction with codes above the rule names](../screens/plain-language-before.png) | ![New introduction, plain rule names, first finding hint and glossary](../screens/plain-language-after.png) |

## Checks

- `python -B -m pytest -q --tb=short tests/test_app.py::test_plain_language_first_screen tests/test_app.py::test_demo_exact_totals_and_explicit_run tests/test_app.py::test_evidence` exited 0 with five passes.
- One full `python -B -m pytest -v -rs --tb=short` run (14:46–14:48 IST) exited 0. 176 passed, 0 failed and the optional live provider test was skipped in 104.42 s. The complete JSON exports for golden, demo, heldout and heldout2 matched all four [unchanged SHA-256 pins](../../tests/test_robustness.py#L18-L40).
- The browser check opened the glossary and ran the demo. The public banner and limitations remained visible. The first finding, `REC-001:I000265`, showed zero matches. The cards showed ₹303.32 in possible overcharges and ₹27,056.77 in payouts not found yet, pending review. There were 35 findings.
- An in-memory AppTest comparison of the base and updated demo downloads matched all 12 uncompressed workbook parts checked, including all five worksheet XML files. The comparison excluded timestamp metadata (`docProps/core.xml`). The engine, workbook code and inputs were unchanged.

The first browser check matched the hint before results loaded. Waiting for the actual result fixed the check. The first comparison stopped while printing a rupee sign. Escaping console output let it finish. Both checks then exited 0. No timed study with new users was conducted.
