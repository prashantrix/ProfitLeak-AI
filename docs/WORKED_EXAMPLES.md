# Historical hand-calculated examples · SYN-INR-v1

**EX-1 below is retired for the December engine.** The INR 60.00 in example A is an
illustrative refund principal. The current synthetic-1 rule permits INR 20.00 of
return deductions per verified event. REC-002 and REC-006 share a strict INR 1.00
tolerance. G03 has one verified refund and two INR 20.00 charges, leaving INR 20.00
excess. G06 has two verified events with one INR 20.00 charge each, leaving no excess.
See the [current golden calculations](../tests/fixtures/golden/golden.md).

All amounts are synthetic INR. These examples interpret the [dictionary](DATA_DICTIONARY.md) and [SRS](SRS.md). They are paper calculations for requirements review. No marketplace rate, contractual deadline, observed loss or runtime result is implied.

## Assumptions for these examples only

Use fictional rule EX-1 for deliveries from 2026-12-01T00:00:00Z inclusive to 2027-01-01T00:00:00Z exclusive. The fee magnitude is 0.05 × (proceeds + signed discount) before tax and refunds. An unknown or negative base leaves the fee unknown. Round the nonnegative fee magnitude once to paise using decimal half-up, then apply a negative sign. Round the final signed expectation to paise with midpoint ties away from zero. Keep intermediate products exact. The tolerance is INR 0.01. The deadline is 48 elapsed hours after delivery. The synthetic order record establishes the independent allowed refund for a single verified return. None of these parameters applies outside this example profile.

Unless noted, use organization DEMO, store S1, account BANK-A and complete December statements covering the cutoff. All postings in a calculation are visible by that cutoff. Each case is separate except where explicitly linked.

## A · Two items and one payout

Order O-01 has two delivered items. Return R-1 on item 002 independently allows a single total refund of 60.00. All order components below are known. The last two columns are calculated and excluded from the input.

| Item | Proceeds | Discount | Tax | Refund | Credit | Signed fee | Expected net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 001 | 1000.00 | -100.00 | 18.00 | 0.00 | 0.00 | -45.00 | 873.00 |
| 002 | 400.00 | 0.00 | 0.00 | -60.00 | 0.00 | -20.00 | 320.00 |

- Item 001 has a fee base of 1000.00 − 100.00 = 900.00. The expectation is 900.00 + 18.00 − 45.00 = 873.00.
- Item 002 has a fee base of 400.00. The expectation is 400.00 − 20.00 − 60.00 = 320.00. The refund already carries a negative sign.

Payout P-01 contains these seven distinct settlement entries. The SALE for item 001 is already net of discount.

| Entry | Item | Type | Amount | Return |
| --- | --- | --- | ---: | --- |
| E1 | 001 | SALE | 900.00 | — |
| E2 | 001 | TAX | 18.00 | — |
| E3 | 001 | FEE | -47.00 | — |
| E4 | 002 | SALE | 400.00 | — |
| E5 | 002 | FEE | -20.00 | — |
| E6 | 002 | REFUND | -60.00 | R-1 |
| E7 | 002 | REFUND | -60.00 | R-1 |

| Item | Actual net | Expected minus actual | Outcome |
| --- | ---: | ---: | --- |
| 001 | 871.00 | 2.00 | REC-002 candidate. The difference alone cannot prove its cause. |
| 002 | 260.00 | 60.00 | REC-002 and REC-006 describe the same 60.00 excess debit. |

Expected totals are 873.00 + 320.00 = 1193.00. Actual totals are 871.00 + 260.00 = 1131.00. The two impact groups total **62.00**. Adding REC-006 again would incorrectly produce 122.00. Both items are fully linked, so matching coverage is 2/2 even with discrepancies. No recovery is evidenced.

**Bank check.** P-01 links to credits B1 of 1000.00 and B2 of 131.00. After B1, the visible ledger remainder is 131.00 pending the second posting. After B2, 1131.00 − (1000.00 + 131.00) = 0.00. This reconciles the payout while leaving the 62.00 item-level candidates intact.

**Controls.** A repeated export of E6 with identical verified identity and content in place of E7 leaves one debit, actual 320.00 and delta 0.00 for item 002. Two supported parts of R-1 for 25.00 and 35.00 also total the allowed 60.00. Neither case justifies REC-006. Without the independent event link, leave the duplicate interpretation unresolved.

## B · Deadline and absence

Item O-02/001 was delivered at 2026-12-10T10:30:00+05:30, or 2026-12-10T05:00:00Z. Adding 48 hours gives 2026-12-12T05:00:00Z. For each row use the stated cutoff and search only this organization, store, INR, order and item from delivery through the cutoff. No linked entry exists.

| Case | Cutoff UTC on 12 December 2026 | Settlement coverage | REC-001 result |
| --- | --- | --- | --- |
| B1 | 04:59:59 | Complete | Pending |
| B2 | 05:00:00 | Complete | Pending at equality |
| B3 | 05:00:01 | Complete through cutoff | One missing candidate with bounded absence evidence |
| B4 | 05:00:01 | Ends at 05:00:01 exclusive | Incomplete, no missing finding |

An earlier gap, relevant quarantined row or plausible unresolved entry also blocks absence. B3 has no actual posting. Actual net and delta remain null. A later entry requires a fresh run and cannot alter the historical query.

## C · Precision, tolerance and unknowns

Item O-03/001 has proceeds 100.10 and every other order component explicitly zero. Its fee magnitude is 100.10 × 0.05 = 5.005, rounded to 5.01. Expected net is 95.09. Vary just the observed actual net except in C4.

| Case | Actual | Delta | Interpretation |
| --- | ---: | ---: | --- |
| C1 | 95.08 | 0.01 | At tolerance, no REC-002 |
| C2 | 95.07 | 0.02 | Above tolerance, REC-002 for the full 0.02 |
| C3 | 95.10 | -0.01 | Overpayment, zero loss contribution |
| C4 | 95.08 | null | Missing independent rate makes expectation unknown. Do not derive it from the payout. |

An explicit sale of 20.00 and linked reversal of −20.00 give a known net of 0.00. An absent or unallocated movement cannot establish that balance.

## D · Combined receipt and a reversal

Separate from A, a trusted allocation splits bank credit B3 of 500.00 across payouts P-02 of 300.00 and P-03 of 200.00. The remainder is 500.00 − 300.00 − 200.00 = 0.00. A later linked debit B4 of −200.00 reverses the P-03 portion only. Bank movement now totals 300.00, P-02 stays balanced and P-03 has 200.00 outstanding for review. No automatic loss or order-level finding follows. With no trusted split, retain the full credit as unallocated even if both totals coincide.
