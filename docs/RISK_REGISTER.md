# Risk register

| ID | Risk | Severity | Likelihood | Owner | Mitigation | Verification | Residual risk |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R01 | Secrets or seller records enter Git or sync storage | High | Possible | Project owner | Keep sensitive files outside the workspace. Review staged files and use Git exclusions. | [T00.1 path tests](evidence/T00.1.md) | Git cannot detect sensitive content in allowed files or control syncing. |
| R02 | Unsupported fees inflate estimated losses | High | Possible | Project owner | Require independent rules and coverage before classifying a discrepancy. | Pending T08.5 and T08.6 | Marketplace support remains unverified. |
| R03 | A stale PASS lets dependent work proceed without proof | High | Possible | Project owner | Recheck prerequisites against the identified revision and review before merge. | [T00.2 baseline](evidence/T00.2.md) | Manual review can miss later drift. |
| R04 | Rule changes alter historical totals | High | Possible | Project owner | Version rules and retain snapshots and regression fixtures. | Pending T08.2 and T08.5 | No financial engine exists to verify yet. |
| R05 | Vendor claims or stale guidance drive scope | High | Possible | Project owner | Label sources and test contrary examples with sellers. | [T01.1 review](evidence/T01.1.md) | No direct validation of exports, demand or competitor performance. |
| R06 | Synthetic cases omit real seller exceptions | High | Likely | Project owner | Label all scenarios synthetic and validate real coverage before marketplace claims. | [T01.2 gaps](research/T01.2.md) | No authorized samples or interviews available. |
| R07 | Demo findings mistaken for real losses or recoveries | High | Possible | Project owner | Label every output synthetic and separate candidate, confirmed and received amounts. | [ADR-0001 scope](decisions/0001-synthetic-mvp.md), verify rendered outputs in T14.1 | Output labels and totals await implementation. |
| R08 | A high match rate hides gaps in statement periods or eligibility | High | Possible | Project owner | Show denominator, excluded counts, reasons and statement coverage separately. | [SRS controls](SRS.md#dashboard-and-workbook-controls), test in T10.3 | Eligibility rules and actual rendering remain unverified. |
| R09 | A cutoff or sign error creates a false shortfall | High | Possible | Project owner | Check UTC boundaries, signed components, reversal allocation and unknowns. | [T02.2 examples](WORKED_EXAMPLES.md), retest at T08.1–T08.7 | Arithmetic checks cannot establish runtime correctness. |
