# <task ID> — <objective>

- Date and time — <ISO timestamp with offset>
- Revision — <commit or base SHA, branch and working-tree changes>
- Environment — <OS, tools, versions and relevant services>
- Prerequisites — <IDs, evidence links and recheck results>
- Fixtures — <provenance, size and hashes where useful>
- Reviewer — <human or AI, name and date>

## Acceptance checks

| Check ID | Requirement and criterion | Command or manual steps | Exit code | Expected | Actual sanitized output | PASS / FAIL / NOT RUN |
| --- | --- | --- | --- | --- | --- | --- |
| <ID> | <criterion> | <reproducible steps> | <code or N/A> | <expected> | <observed> | <result> |

Record failed attempts, retries and counts of passed, failed and skipped tests. Explain omitted checks. Remove secrets, personal identifiers and raw financial records.

## Review and disposition

- Financial accuracy — <independent expected values, precision, coverage, conservation and duplicate impact, or explain why inapplicable>
- Security — <access boundaries, sensitive data, diff review and residual risks>
- Limitations and blockers — <unverified areas, owner and next action>
- Task status — <state supported by evidence>
- Traceability — <progress, matrix, decisions and risk links>
