# SYNTHETIC SynthMart India · 12-item hand calculation

This hand-written INR fixture uses synthetic-1. Statements cover [2026-08-01, 2026-11-01) in India. Evaluate on 2026-12-15. Delivery + 7 days starts eligibility. The deadline is seven more days later. Require a strictly later observation and complete coverage through that deadline. Use delivery to select the rate in [effective_from, effective_to). Round commission half up to paise. Subtract shipping once. Every distinct REFUND verifies one event with one permitted 20.00 debit. Net delta equals expected minus actual. Unknowns remain null.

## Source calculations

- G01 and G02 share O1 but have separate item keys. Each owes 10% × 200 = 20 commission and 10 shipping. Expected 200 − 20 − 10 = 170. G01 delivered Aug 3, eligible Aug 10, due Aug 17. No SALE exists in the covered ledger, so REC-001 has no observed delta. G02 E01–E03 sum to 200 − 25 − 10 = 165. REC-002 delta 170 − 165 = 5 exceeds 1.
- G03 E04–E09. Commission 10% × 300 = 30. Expected 300 − 30 − 10 − 50 − 20 = 190. Actual subtracts another 20 for R3, leaving 170. REC-006 delta 190 − 170 = 20. Commission is correct.
- G04 has no delivery or fee date. G05 delivered Nov 2, due Nov 16 outside coverage. Expected 200 − (10% × 200) − 10 = 170. Neither absence qualifies.
- G06 E10–E16. R6A and R6B each permit one debit. Both nets equal 300 − (10% × 300) − 10 − 50 − 20 − 50 − 20 = 120. Delta zero.
- G07 E17–E19. Count E18 once. Both nets are 200 − (10% × 200) − 10 = 170. Delta zero.
- G08 E20–E22. Expected 200 − (10% × 200) − 10 = 170. Actual 200 − 21 − 10 = 169. Delta 1 equals tolerance.
- G09 E23–E25. Actual 200 − 15 − 10 = 175. No rate supports a comparison.
- G10 E26–E28. Expected 200 − (10% × 200) − 10 = 170. Actual 200 − 17 − 10 = 173. Delta −3 is an overpayment.
- G11 E29–E31. 10% × 200.05 = 20.005 rounds to 20.01. Both nets equal 200.05 − 20.01 − 10 = 170.04. Delta zero.
- G12 E32–E34. Both nets equal 300 − (10% × 300) − 10 = 260. Delta zero.

| Item | Expected | Actual | Delta |
| --- | ---: | ---: | ---: |
| G01 | 170.00 | null | null |
| G02 | 170.00 | 165.00 | 5.00 |
| G03 | 190.00 | 170.00 | 20.00 |
| G04 | null | null | null |
| G05 | 170.00 | null | null |
| G06 | 120.00 | 120.00 | 0.00 |
| G07 | 170.00 | 170.00 | 0.00 |
| G08 | 170.00 | 169.00 | 1.00 |
| G09 | null | 175.00 | null |
| G10 | 170.00 | 173.00 | -3.00 |
| G11 | 170.04 | 170.04 | 0.00 |
| G12 | 260.00 | 260.00 | 0.00 |

## Payout proof

- SYNTHETIC-P1 = 165 + 170 + 120 + 170 = 625.00 = B1 300 + B2 325.
- SYNTHETIC-P2 = 169 + 175 + 173 = 517.00 = B3 on Aug 24, five days after Aug 19.
- SYNTHETIC-P3 = 170.04 + 260 = 430.04 = B4.
- Signed unique ledger = bank = 625 + 517 + 430.04 = 1572.04. The raw ledger includes a second copy of E18 and sums to 1552.04.
- Known positive anomaly deltas = 5 + 20 = 25.00. Exclude missing payments, unknowns, tolerance and overpayments. No actual recovery is asserted.
