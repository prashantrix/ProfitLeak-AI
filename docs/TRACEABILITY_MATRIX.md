# Traceability

| Requirement | Design reference | Task | Test | Evidence | Status |
| --- | --- | --- | --- | --- | --- |
| Preserve workspace and initialize Git without application code | AGENTS.md §§1, 4, 12 | T00.1 | A original hash, B layout, D Git inventory | [Checks](evidence/T00.1.md) | PASS |
| Exclude sensitive files and provide empty settings | AGENTS.md §§4, 10 | T00.1 | C ignore rules and placeholder values | [Checks](evidence/T00.1.md) | PASS |
| Ground status in inspected work | [Inventory](GOVERNANCE.md#inventory-at-t001) | T00.2 | G1 prerequisite and G4 records | [Checks](evidence/T00.2.md) | PASS |
| Document risks and change control | [Change control](GOVERNANCE.md#change-control) | T00.2 | G2 review and G5 exclusions | [Checks](evidence/T00.2.md) | PASS |
| Supply reusable decision and verification records | AGENTS.md §§11, 13 | T00.2 | G3 templates | [Checks](evidence/T00.2.md) | PASS |

FR-001 through FR-018 remain NOT_STARTED. Initialization establishes no functional test results.
