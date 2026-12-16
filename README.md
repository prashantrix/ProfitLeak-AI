# ProfitLeak AI

Find it. Investigate it. Recover it.

ProfitLeak AI compares synthetic orders, settlement postings and bank credits using deterministic INR rules. The local Streamlit app lets you inspect candidate findings and their source rows.

## Run the app

From the repository root with Python 3.11, use a virtual environment. In PowerShell run

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-ui.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open [the local app](http://127.0.0.1:8501), keep **Demo dataset (SYNTHETIC)**
selected and press **Run reconciliation**. Use the rule and evidence filters,
then select a row or choose an ID in **Evidence for finding**. Use **Sort by**
for exact numeric ordering. A dash means the amount is unknown.

**Upload my files** accepts four synthetic UTF-8 CSVs, up to 20 MiB each.
Use the [demo](datasets/synthetic/demo) as the format example for orders,
settlements, bank transactions and the fee rate card. Check the
[CSV policy](docs/DATA_DICTIONARY.md#current-synthetic-1-csv-loading-policy).
Supply complete statements for the declared interval. The app cannot independently
establish that a file contains every posting.

The demo manifest fixes the coverage start and observation date. The end date is
exclusive. The engine fixes eligibility at delivery plus seven days and allows
seven more days for settlement. Tolerance and return allowance accept plain INR
decimals. Changes clear previous results. Uploads are processed in memory and
the widgets reset after each run attempt. Reattach the four files to rerun.
Results stay in the current Streamlit session. Use **Clear results** when done.
Keep this single-user demo local and use fictional data only.

Run the UI tests with `python -B -m pytest tests/test_app.py -q` in that environment.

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
