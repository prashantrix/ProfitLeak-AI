# ProfitLeak AI

Find it. Investigate it. Recover it.

ProfitLeak AI is a planned tool for comparing marketplace orders, settlement entries and bank deposits. Deterministic rules will calculate differences. AI explanations will require supporting evidence. No application or marketplace integration is available yet.

## Synthetic engine limitations

REC-002 and REC-006 have a **₹1.00 blind spot** per fee component or verified
return. Excess up to and including ₹1.00 produces no finding, even when small
differences add up across items. A ₹21.01 return charge against a ₹20.00
allowance flags the full ₹1.01. Unverified deductions appear separately for review.
REC-001 unpaid exposure remains pending review because a later credit may arrive.
These synthetic results do not establish recovered cash or marketplace accuracy.

## Start here

Use the [governance guide](docs/GOVERNANCE.md) for the baseline inventory, change reviews and templates.

Read [AGENTS.md](AGENTS.md) for the specification and ordered backlog. Check [progress](docs/PROGRESS.md), [risks](docs/RISK_REGISTER.md) and [traceability](docs/TRACEABILITY_MATRIX.md) before starting a task.

The backend, frontend and database folders reserve space for future work. Keep reviewed synthetic fixtures in `datasets/synthetic/`. Keep customer files and secrets outside this workspace, including synced folders. Git exclusions do not prevent cloud sync.

The [initialization checks](docs/evidence/T00.1.md) use PowerShell and Git. No application dependencies or credentials are required.
