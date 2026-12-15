# Initial risks

| ID | Risk | Severity | Likelihood | Owner | Mitigation | Verification | Residual risk |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R01 | Secrets or seller records enter Git or sync storage | High | Possible | Project owner | Keep sensitive files outside the workspace. Review staged files and use Git exclusions. | [T00.1 path tests](evidence/T00.1.md) | Git cannot detect sensitive content in allowed files or control syncing. |
| R02 | Unsupported fees inflate estimated losses | High | Possible | Project owner | Require independent rules and coverage before classifying a discrepancy. | Pending T08.5 and T08.6 | Marketplace support remains unverified. |
