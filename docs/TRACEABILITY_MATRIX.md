# Traceability

| Requirement | Design reference | Task | Test | Evidence | Status |
| --- | --- | --- | --- | --- | --- |
| Preserve workspace and initialize Git without application code | AGENTS.md §§1, 4, 12 | T00.1 | A original hash, B layout, D Git inventory | [Checks](evidence/T00.1.md) | PASS |
| Exclude sensitive files and provide empty settings | AGENTS.md §§4, 10 | T00.1 | C ignore rules and placeholder values | [Checks](evidence/T00.1.md) | PASS |
| Ground status in inspected work | [Inventory](GOVERNANCE.md#inventory-at-t001) | T00.2 | G1 prerequisite and G4 records | [Checks](evidence/T00.2.md) | PASS |
| Document risks and change control | [Change control](GOVERNANCE.md#change-control) | T00.2 | G2 review and G5 exclusions | [Checks](evidence/T00.2.md) | PASS |
| Supply reusable decision and verification records | AGENTS.md §§11, 13 | T00.2 | G3 templates | [Checks](evidence/T00.2.md) | PASS |
| Define segment and interview questions | [Interview guide](research/T01.1-interview.md) | T01.1 | R1 screening and questions | [Checks](evidence/T01.1.md) | PASS |
| Separate workflow and competitor evidence from hypotheses | [Feasibility](research/T01.1.md) | T01.1 | R2 sources, R3 safeguards, R4 links | [Checks](evidence/T01.1.md) | PASS |
| Record unavailable inputs and rule limitations | [Provenance](research/T01.2.md) | T01.2 | P1 inventory and P2 sources | [Checks](evidence/T01.2.md) | PASS |
| Scope synthetic fallback | [Coverage](research/T01.2.md#proposed-synthetic-fallback) | T01.2 | P3 cases and P4 records | [Checks](evidence/T01.2.md) | PASS |
| Accept one format and freeze P0 scope | [ADR-0001](decisions/0001-synthetic-mvp.md#decision) | T01.3 | S1 approval and S2 boundaries | [Checks](evidence/T01.3.md) | PASS |
| Define fee availability, unsupported claims and demo goals | [Rule boundaries](decisions/0001-synthetic-mvp.md#fee-rules-and-financial-boundaries) | T01.3 | S3 financial review, S4 timing and S5 records | [Checks](evidence/T01.3.md) | PASS |

FR-001 through FR-018 remain NOT_STARTED. Research establishes no functional test results.
