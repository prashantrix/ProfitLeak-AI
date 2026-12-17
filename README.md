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
then choose an ID in **Evidence for finding**. Expand **Key fields · full source rows**
to read every field without horizontal scrolling. Use **Sort by**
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

## Configure optional explanations locally

Every finding has a **Rule-based** explanation with amounts from the engine,
possible causes and checks you can do offline. To enable **Ask AI to explain**,
choose a model that supports [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs).
In PowerShell 7, set both variables in the same terminal before starting the app.

```powershell
$env:OPENAI_API_KEY = Read-Host "OpenAI API key" -MaskInput
$env:OPENAI_MODEL = Read-Host "Model ID"
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Keep the key out of files, command history and Git. Close the terminal when done.
Missing either variable leaves the app offline. A click sends OpenAI a random
alias, the rule, selected numeric fields and fixed observations with local
evidence labels. Raw rows, business IDs, references and uploaded prose stay
local. Use synthetic data only. API usage may incur charges.

The model prioritizes approved hypotheses and checks. The app validates the
response against the evidence before showing **AI-assisted, validated**.
Validation checks wording and citations. A hypothesis still needs human review.
The request has a 20-second SDK timeout and retries are disabled. An invalid
response or provider failure leaves the rule-based guidance visible. Each
result stays in session memory for that finding and evidence until the run clears.

The test suite uses mocks by default. For a single optional synthetic request
with both variables set, install pytest in the same environment and run

```powershell
$env:PROFITLEAK_LIVE = "1"
.\.venv\Scripts\python.exe -m pytest tests/test_explain.py::test_live_synthetic -q
Remove-Item Env:PROFITLEAK_LIVE
```

Run the UI tests with `python -B -m pytest tests/test_app.py -q` in that environment.

## Download an Excel report

Run reconciliation, then select **Download Excel report**. The app builds
`ProfitLeak-report.xlsx` in memory on click. Your browser handles saving the file.
The report includes the full run, even when the table is filtered.

| Sheet | What to review |
| --- | --- |
| Summary | Run date, coverage, rule version, rate card hash, input counts, candidate totals and limitations |
| Findings | Amounts in INR, explanations, review checks and any absence query |
| Evidence | Finding and evidence IDs, source files and CSV row numbers. Follow source_line to the Evidence row with the shared fields. |
| Unverified returns | Excluded cases with signed debits, offsets and the reason for exclusion |
| Control totals | Input counts, unmatched entries, payouts, bank credits, item status, amounts and entry links |

REC-002 and REC-006 deltas make up overcharges. REC-001 contributes expected net
to unpaid exposure pending review. Unknown amounts remain blank. Amounts are
numeric values with two displayed decimals. If an amount or total exceeds
15 significant digits or 15 integer digits, the app blocks the download
and keeps the reconciliation available for review.

Return links cover the order and that event’s refund and deduction rows.
The app checks each worksheet against the 1,048,576-row limit including the header
before creating any cells. Oversized reports are blocked.

Only validated explanations already available for the same finding and evidence
in this session appear as **AI-assisted, validated**. All others use **Rule-based**
guidance. Downloading makes no AI request. Formula-like prefixes are neutralized and text stays literal.
To recover the original text, remove one leading apostrophe if present.
Then read left to right, taking each doubled backslash as one literal
backslash and each remaining backslash followed by u and four hexadecimal
digits as a control character. The export blocks fields longer than 32,767
characters after escaping.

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
