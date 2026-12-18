# ProfitLeak AI

## Quick start

ProfitLeak AI checks fictional INR orders against settlement entries and bank credits.
Pick a candidate, follow its source rows and verify the arithmetic.
See the [Codex evidence pack](docs/CODEX_EVIDENCE.md) and [three-minute walkthrough](docs/DEMO_SCRIPT.md).

Use Python 3.11. Extract the [runnable source ZIP](https://github.com/prashantrix/ProfitLeak-AI/archive/refs/heads/main.zip)
or clone the [main branch](https://github.com/prashantrix/ProfitLeak-AI/tree/main).
Open the folder containing `app.py`. The third command checks both interface modes. No API key is required.

### PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B -m pytest -q tests/test_app.py::test_demo_modes
.\.venv\Scripts\python.exe -m streamlit run app.py
```

### Bash

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -B -m pytest -q tests/test_app.py::test_demo_modes
.venv/bin/python -m streamlit run app.py
```

On the Windows clean-room machine, pip 24.0 needed the system certificate store.
If you see `CERTIFICATE_VERIFY_FAILED` with that version, set
`$env:PIP_USE_FEATURE = "truststore"` in PowerShell before retrying the install.
Keep TLS verification enabled.

## Run the app

To restrict the demo to the bundled data, set `$env:PROFITLEAK_PUBLIC = "1"`
in PowerShell or `export PROFITLEAK_PUBLIC=1` in Bash before starting Streamlit.
Confirm **Public demo, synthetic data only** appears and the upload option is absent.
Public mode uses rule-based explanations only, even when API credentials are configured.
The server still binds to localhost. Leave the variable
unset for the default local workflow.

Open [the local app](http://127.0.0.1:8501), keep **Demo dataset (SYNTHETIC)**
selected and press **Run reconciliation**. Use the rule and evidence filters,
then choose an ID in **Evidence for finding**. Expand **Key fields · full source rows**
to read every field without horizontal scrolling. Use **Sort by**
for exact numeric ordering. A dash means the amount is unknown.

## Use your own data

Run the app locally with the default settings and choose **Upload my files**.
Uploads are turned off on the public demo. Use fictional data only.

Prepare four UTF-8 CSV files with amounts in INR only. Put the header on the
first line and one record per line after it. Each file can contain up to
100,000 data rows and must be at most 20 MiB, including the header.

The files in [`datasets/synthetic/demo/`](datasets/synthetic/demo/) show the format.
Copy the required headers below. Column order can vary. The app ignores extra columns.

`orders.csv`

```csv
order_id,order_item_id,order_date,delivery_date,status,category,item_proceeds,currency
```

`settlements.csv`

```csv
entry_id,payout_id,settlement_date,order_item_id,entry_type,amount,currency,return_id
```

`bank_transactions.csv`

```csv
txn_id,txn_date,amount,currency,reference,narration
```

`fee_rate_card.csv`

```csv
category,effective_from,effective_to,commission_percent,shipping_fee
```

See the [CSV policy](docs/DATA_DICTIONARY.md#current-synthetic-1-csv-loading-policy) for field formats.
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
with both variables set, run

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

## Limits

- Every result is a candidate for human review. Validation so far covers synthetic data only.
- The app supports only the fixed SynthMart India format above. It cannot import Amazon, Flipkart or Meesho reports directly and has no column mapper.
- Fee checks use the rate card you supply. The app uses the item category and delivery date to find the applicable commission percentage and shipping fee. It does not know real marketplace fee rules.
- The engine runs in memory and is designed for small sellers. It rejects any file with more than 100,000 data rows.
- Three rules run. REC-001 checks missing settlement, REC-002 checks commission and shipping charges, and REC-006 checks excess deductions for a verified return.
- Payouts and bank credits match only by exact reference after trimming. Amounts and dates alone cannot establish a match.
- AI explanations are optional. The offline engine and rule-based guidance work without a provider.
- The public demo setting removes the upload interface. It provides no authentication or multi-user isolation.

REC-002 and REC-006 have a **₹1.00 blind spot** per fee component or verified
return. Excess up to and including ₹1.00 produces no finding, even when small
differences add up across items. A ₹21.01 return charge against a ₹20.00
allowance flags the full ₹1.01. Unverified deductions appear separately for review.
REC-001 unpaid exposure remains pending review because a later credit may arrive.
These synthetic results do not establish recovered cash or marketplace accuracy.

## Roadmap

Today the single-user Streamlit app processes uploads temporarily and uses no database.

Future work only. None of these features is implemented.

- A column mapper would match real marketplace report columns to the required headers above.
- A larger-file engine would handle files with more than 100,000 data rows.
- If sellers confirm demand, the app could add a FastAPI backend, Postgres and user accounts.

## Verification and license

Run `python -B -m pytest -q -rs` with the virtual environment active for the full suite.
[CI](.github/workflows/ci.yml) runs it on pushes and pull requests.
[Weekly regression](.github/workflows/weekly.yml) checks the complete golden,
demo, heldout and heldout2 exports against their pinned hashes. Run it locally
with `python -B -m pytest -q tests/test_robustness.py::test_complete_export_bytes`.

Released under the [MIT license](LICENSE). See the [Codex evidence pack](docs/CODEX_EVIDENCE.md)
for the branch history and verification status.

## Project records

Use the [governance guide](docs/GOVERNANCE.md) for the baseline inventory, change reviews and templates.

Read [AGENTS.md](AGENTS.md) for the specification and ordered backlog. Check [progress](docs/PROGRESS.md), [risks](docs/RISK_REGISTER.md) and [traceability](docs/TRACEABILITY_MATRIX.md) before starting a task.

Keep reviewed synthetic fixtures in `datasets/synthetic/`. Keep customer files and secrets outside this workspace, including synced folders. Git exclusions do not prevent cloud sync.

The [initialization checks](docs/evidence/T00.1.md) describe the original tree and use PowerShell and Git. No application dependencies or credentials are required.
