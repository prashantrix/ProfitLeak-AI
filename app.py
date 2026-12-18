"""Local, in-memory review of synthetic settlement evidence."""
import json
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import streamlit as st

import engine
from engine import explain as ex
from engine import export
from engine.core import WEEK
from engine.inputs import BANK, CARD, LEDGER, ORDERS, money

DEMO = Path(__file__).resolve().parent / "datasets/synthetic/demo"
SOURCE = "Demo dataset (SYNTHETIC)"
UPLOADS = {ORDERS: "Orders", LEDGER: "Settlements", BANK: "Bank transactions", CARD: "Fee rate card"}
RULES = {
    "REC-001": "Missing payout",
    "REC-002": "Wrong fee charged",
    "REC-006": "Extra deduction on a return",
}
CHECKS = {
    "REC-001": "The payout window has passed and no payment entry exists for the item in the report.",
    "REC-002": "The marketplace charged more than expected for commission or shipping.",
    "REC-006": "The marketplace took more than allowed for one returned item.",
}
FAILURE = "Reconciliation could not finish. Check the inputs and try again."


def number(value):
    return "—" if value is None else f"{Decimal(value):,.2f}"


def rupees(value):
    return "—" if value is None else "₹" + number(value)


def clear_result():
    for key in ("result", "errors", "failure", "rule", "state", "sort", "explanations", "run_date", "export_error"):
        st.session_state.pop(key, None)


def settings(defaults):
    start = date.fromisoformat(defaults["coverage_start"])
    cutoff = date.fromisoformat(defaults["as_of"])
    st.subheader("Settings")
    end = st.date_input("Coverage end · exclusive", date.fromisoformat(defaults["coverage_end"]),
                        min_value=start + timedelta(days=1), max_value=cutoff + timedelta(days=1),
                        key="end", on_change=clear_result,
                        help="First day outside the statement. Include only days fully covered.")
    tolerance = st.text_input("Amount tolerance (INR)", defaults["amount_tolerance"],
                              key="tolerance", on_change=clear_result,
                              help="Only a fee or return excess strictly above this amount is flagged.")
    allowance = st.text_input("Return allowance (INR)", defaults["return_allowance"],
                              key="allowance", on_change=clear_result,
                              help="Permitted total deduction for each verified return ID.")
    st.text_input("Settlement window (days)", f"{WEEK.days} + {WEEK.days} = {2 * WEEK.days}",
                  disabled=True, help="Fixed by the rule version. Delivery to eligibility, then time to pay.")
    st.caption(f"Coverage starts {start.isoformat()}  \nAs of {cutoff.isoformat()}")
    return dict(coverage_end=end.isoformat() if end else None,
                amount_tolerance=tolerance, return_allowance=allowance)


def run(demo, uploads, defaults, options):
    clear_result()
    problems = []
    if not options["coverage_end"]:
        problems.append("Select the first day outside coverage.")
    for field, label in (("amount_tolerance", "Amount tolerance"), ("return_allowance", "Return allowance")):
        try:
            if money(options[field]) < 0:
                raise ValueError
        except ValueError:
            problems.append(f"{label} must be a nonnegative decimal with at most two decimal places.")
    if problems:
        st.session_state.errors = problems
        return
    progress = st.progress(0, text="Reading CSV inputs…")
    try:
        if demo:
            files = {name: (DEMO / name).read_bytes() for name in UPLOADS}
            manifest = defaults | options
        else:
            # Never infer upload sizes, counts or identities from demo files.
            files = {name: obj.getvalue() for name, obj in uploads.items()}
            manifest = {k: defaults[k] for k in ("coverage_start", "as_of", "RULES_VERSION")} | options
        progress.progress(25, text="Validating four files…")
        errors = engine.validation_errors(files)
        if errors:
            st.session_state.errors = errors
            return
        progress.progress(55, text="Matching postings and checking three rules…")
        result = engine.reconcile(files, manifest)
        progress.progress(100, text="Reconciliation complete")
        st.session_state.result = result
        st.session_state.run_date = date.today().isoformat()
        try:
            export.preflight(result, demo=demo, run_date=st.session_state.run_date)
        except export.ExportLimit as exc:
            st.session_state.export_error = str(exc)
    except engine.CSVValidationError as exc:
        st.session_state.errors = exc.messages
    except Exception:
        st.session_state.failure = True
    finally:
        progress.empty()


def sidebar(defaults, public):
    st.header(":primary[:material/finance_mode:] ProfitLeak AI", anchor=False)
    if public:
        st.caption("Data source")
        st.text(SOURCE)
        demo = True
    else:
        source = st.radio("Data source", [SOURCE, "Upload my files"], key="source", on_change=clear_result)
        demo = source == SOURCE
    uploads = {}
    if not demo:
        st.caption("Synthetic CSVs only · 20 MiB per file. Files clear after each attempt.")
        for name, label in UPLOADS.items():
            uploads[name] = st.file_uploader(label, type=["csv"], max_upload_size=20,
                                             key=f"{st.session_state.epoch}_{name}", on_change=clear_result)
    options = settings(defaults)
    ready = demo or all(obj is not None for obj in uploads.values())
    if st.button("Run reconciliation", key="run", type="primary", icon=":material/play_arrow:",
                 width="stretch", disabled=not ready):
        run(demo, uploads, defaults, options)
        if not demo:
            # Retire all four widgets, including their raw buffers, after success or failure.
            st.session_state.epoch += 1
            st.rerun()
    if st.session_state.get("result") is not None:
        st.button("Clear results", icon=":material/delete_outline:", on_click=clear_result, width="stretch")
    return demo, ready


def rule_label(rule):
    return f"{RULES[rule]} ({rule})" if rule in RULES else rule


def introduction(demo):
    with st.container(border=True):
        st.subheader("What this does", anchor=False)
        st.write("Online marketplaces deduct fees before paying sellers, and mistakes can happen. "
                 "This tool compares orders, the marketplace’s settlement report and bank credits "
                 "to flag possible underpayments. The demo data is fictional.")
    for column, rule in zip(st.columns(3, border=True), RULES):
        column.markdown(f"**{rule_label(rule)}**")
        column.write(CHECKS[rule])
    first = "the first **Missing payout** finding" if demo else "the first finding, if there is one"
    st.info(f"**Start here**  \nSelect **Run reconciliation** in the sidebar. "
            f"Under **Evidence for finding**, open {first}. "
            "You’ll see the order, how the amount was calculated and which records were checked.")


def glossary():
    with st.expander("Glossary"):
        st.markdown(
            "**Settlement** — What the marketplace pays the seller after fees and other adjustments.  \n"
            "**Ledger entry** — One line in the report showing money added or taken away.  \n"
            "**Bank credit** — Money paid into the seller’s bank account.  \n"
            "**Commission** — The fee the marketplace takes for a sale.  \n"
            "**Delta** — The difference between the expected and recorded amounts.  \n"
            "**Unpaid exposure** — Expected payouts missing from the report that may still arrive.  \n"
            "**Evidence** — The records, calculations and searches behind a finding."
        )


def headline(result):
    s = result.summary
    fees = s["overcharges_by_rule"]
    counts = s["by_rule"]
    with st.container(horizontal=True, vertical_alignment="center"):
        st.caption("RUN SUMMARY   /   INR")
        st.space("stretch")
        st.caption(f"{len(result.items):,} items  ·  {s['context']['RULES_VERSION']}")
    with st.container(key="summary"):
        left, middle, right = st.columns(3, border=True)
    with left:
        st.metric("Possible overcharges", rupees(s["overcharges"]))
        st.caption(f"REC-002 {rupees(fees['REC-002'])}  ·  REC-006 {rupees(fees['REC-006'])}")
    with middle:
        st.metric("Payouts not found yet", rupees(s["unpaid_exposure_pending_review"]))
        st.caption("REC-001 · pending review, may be paid later")
    with right:
        st.metric("Findings to review", str(len(result.findings)))
        st.caption("  ·  ".join(f"{r} ({counts[r]})" for r in RULES))
    if (s["absence_check_incomplete"] or s["unmatched_entry_ids"]
            or any(c["quarantined"] for c in s["counts"].values())
            or any(p["status"] != "BALANCED" for p in s["payouts"].values())
            or s["by_status"].get("INSUFFICIENT") or s["by_status"].get("PARTIAL")):
        st.warning("Some records could not be reconciled. Check run controls before using these totals.")


def controls(summary):
    c = summary["context"]
    with st.expander("Run controls", icon=":material/tune:"):
        st.text(f"Coverage [{c['coverage_start']}, {c['coverage_end']})  ·  As of {c['as_of']}  ·  "
                f"RULES_VERSION {c['RULES_VERSION']}")
        st.caption(f"Tolerance {rupees(c['amount_tolerance'])}  ·  Allowance {rupees(c['return_allowance'])} "
                   "per verified return. Loaded = used + duplicate export + quarantined.")
        st.dataframe([{"File": name, "Loaded": v["loaded"], "Used": v["used"],
                       "Duplicate export": v["duplicate_export"], "Quarantined": v["quarantined"]}
                      for name, v in summary["counts"].items()], hide_index=True)
        unmatched = summary["unmatched_entry_ids"]
        st.text(f"Unmatched entries {len(unmatched)}  ·  UNVERIFIED_RETURN {summary['unverified_return_count']}"
                f"  ·  Unverified debits {summary['unverified_debit_count']}")
        if unmatched:
            st.dataframe({"Unmatched entry ID": unmatched}, hide_index=True)
        if summary["issues"]:
            st.dataframe(summary["issues"], hide_index=True)
        st.caption("Order item statuses")
        st.dataframe([{"Status": k, "Items": v} for k, v in summary["by_status"].items()], hide_index=True)
        st.markdown(f"**Payouts {rupees(summary['ledger_total'])}**  ·  "
                    f"**Bank credits, net {rupees(summary['bank_total'])}**")
        st.dataframe([{"Payout ID": k, "Posted (INR)": number(v["ledger"]),
                       "Bank (INR)": number(v["bank"]), "Status": v["status"],
                       "Transaction IDs": ", ".join(v["transactions"])}
                      for k, v in summary["payouts"].items()], hide_index=True)


def source_table(rows):
    table = []
    for row in rows:
        fields = row["fields"]
        amount = fields.get("amount", fields.get("item_proceeds"))
        details = {k: v for k, v in fields.items() if k not in {
            "entry_type", "status", "amount", "item_proceeds", "entry_id", "return_id", "order_id"
        } and v}
        table.append({"File": row["file"], "Row": row["row"],
                      "Record": fields.get("entry_type") or fields.get("status") or "RATE",
                      "Source ID": fields.get("entry_id") or fields.get("order_id") or "—",
                      "INR": number(amount), "Return ID": fields.get("return_id") or "—",
                      "Key fields": "  ·  ".join(f"{k}={v}" for k, v in details.items())})
    if table:
        st.dataframe(table, hide_index=True, column_config={
            "File": st.column_config.TextColumn(width=145), "Row": st.column_config.NumberColumn(width=60),
            "Record": st.column_config.TextColumn(width=185), "INR": st.column_config.TextColumn(width=95),
            "Source ID": st.column_config.TextColumn(width=105),
            "Return ID": st.column_config.TextColumn(width=105),
            "Key fields": st.column_config.TextColumn(help="Expand full source rows below the table.")})
        with st.expander("Key fields · full source rows"):
            for i, row in enumerate(rows, 1):
                st.text(f"E{i} · {row['file']} · row {row['row']}")
                st.code("\n".join(f"{k} = {v}" for k, v in row["fields"].items()),
                        language=None, wrap_lines=True)


def show_guidance(answer):
    st.markdown(f"**{answer['source']}**")
    st.text(answer["summary"])
    for fact in answer.get("observations", []):
        st.text(f"{fact['text']}  [{', '.join(fact['evidence_ids'])}]")
    for h in answer["hypotheses"]:
        st.text(f"• Hypothesis — {h['text']} Missing evidence — {h['missing_evidence']}")
    st.markdown("**What to check next**")
    for check in answer["recommended_checks"]:
        st.text(f"• {check}")
    for limit in answer["limitations"]:
        st.text(limit)


def explanation(finding):
    st.subheader("Explanation", anchor=False)
    show_guidance(ex.rule_based(finding))
    st.caption("AI explains verified findings. It does not detect or calculate.")
    if ex.public_mode():
        st.caption("Public demo · Rule-based explanations only.")
        return
    if not ex.configured():
        st.caption("AI unavailable · Local API key or model is missing.")
        return
    if finding["evidence_state"] != "SUPPORTED":
        st.caption("AI unavailable · Evidence is incomplete.")
        return
    cache = st.session_state.setdefault("explanations", {})
    key = ex.cache_key(finding)
    if key not in cache and st.button("Ask AI to explain", key=f"ask_{key[1]}",
                                      help="Send only this candidate’s masked facts and amounts to OpenAI."):
        with st.spinner("Checking the explanation against the evidence…"):
            cache[key] = ex.explain(finding)
    if key in cache:
        answer = cache[key]
        if "status" in answer:
            st.caption(f"{answer['status']} · {answer['reason']}")
        else:
            show_guidance(answer)


def evidence(finding, result):
    rule = finding["rule_id"]
    rows = finding["evidence"]
    context = result.summary["context"]
    order = next(r["fields"] for r in rows if r["file"] == ORDERS)
    st.text(f"{finding['finding_id']}   ·   RULES_VERSION {finding['RULES_VERSION']}   ·   "
            f"{finding['evidence_state']}")
    st.subheader(rule_label(rule), anchor=False)
    if rule in ("REC-001", "REC-002"):
        card = next(r["fields"] for r in rows if r["file"] == CARD)
        proceeds, shipping = money(order["item_proceeds"]), money(card["shipping_fee"])
        commission = proceeds - shipping - finding["expected_net"]
        calculation = (f"Commission = round half up({number(proceeds)} × {card['commission_percent']}%, 2)"
                       f" = {number(commission)}")
    if rule == "REC-001":
        item = result.items[finding["order_item_id"]]
        st.write("Delivery started the settlement window. The deadline passed with no matching sale "
                 "in the covered statement. A later credit may still arrive.")
        st.code(f"{calculation}\nExpected net = {number(proceeds)} − {number(commission)} − "
                f"{number(shipping)} = {rupees(finding['expected_net'])}\n"
                f"Delivered {order['delivery_date']} → eligible {item['eligibility_date']} → due {item['deadline']}",
                language=None, wrap_lines=True)
        q = finding["absence_query"]
        st.caption("Q · Absence query · end date excluded")
        st.text(f"{q['file']}  ·  order_item_id = {q['filter']['order_item_id']}  ·  entry_type = "
                f"{q['filter']['entry_type']}  ·  [{q['coverage'][0]}, {q['coverage'][1]})  ·  "
                f"{q['matches']} matches")
    else:
        if rule == "REC-002":
            component = "commission" if finding["component"] == "COMMISSION_FEE" else "shipping"
            st.write(f"The {component} charge exceeded the delivery-date rate card by more than the tolerance.")
            if component == "shipping":
                calculation = f"Scheduled shipping = {rupees(shipping)}"
        else:
            st.write("The returned item has a matching refund. Its net return deductions exceeded the "
                     "allowance for this verified return by more than the tolerance.")
            values = [number(-money(r["fields"]["amount"])) for r in rows
                      if r["file"] == LEDGER and r["fields"]["entry_type"] == "RETURN_DEDUCTION"
                      and r["fields"]["return_id"] == finding["return_id"]]
            calculation = f"Net debited = {' + '.join(values)} = {number(finding['actual_fee'])}"
            st.text(f"Return ID {finding['return_id']}")
        comparison = (f"Excess = {number(finding['actual_fee'])} − "
                      f"{number(finding['expected_fee'])} = {rupees(finding['delta'])} "
                      f"> {rupees(context['amount_tolerance'])} tolerance")
        if finding["actual"] is not None:
            comparison += (f"\nNet after correcting this charge = {number(finding['actual'])} "
                           f"+ {number(finding['delta'])} = {rupees(finding['expected'])}")
        st.code(f"{calculation}\n{comparison}", language=None, wrap_lines=True)
    st.caption("Source rows · CSV header is row 1")
    source_table(rows)
    explanation(finding.to_dict())


def finding_browser(result):
    st.subheader("Findings", anchor=False)
    if result.findings.empty:
        st.info("No candidate findings for the supplied records and settings.")
        return
    left, middle, right = st.columns(3)
    rule = left.selectbox("Rule", ["All rules", *RULES], format_func=rule_label, key="rule")
    state = middle.selectbox("Evidence state", ["All states", "SUPPORTED", "PARTIAL", "INSUFFICIENT"],
                             key="state")
    sort = right.selectbox("Sort by", ["Finding ID", "Largest delta", "Highest expected", "Highest actual"],
                           key="sort")
    rows = result.findings
    if rule != "All rules":
        rows = rows[rows.rule_id == rule]
    if state != "All states":
        rows = rows[rows.evidence_state == state]
    if rows.empty:
        st.info("No findings match these filters.")
        return
    sort_key = {"Largest delta": "delta", "Highest expected": "expected", "Highest actual": "actual"}
    rows = rows.sort_values(sort_key.get(sort, "finding_id"), ascending=sort == "Finding ID", kind="stable")
    ids = rows.finding_id.tolist()
    view = rows[["finding_id", "rule_id", "order_item_id", "expected", "actual", "delta",
                 "evidence_state"]].rename(columns={"rule_id": "rule"})
    for col in ("expected", "actual", "delta"):
        view[col] = view[col].map(number)
    st.caption(f"Showing {len(ids)} of {len(result.findings)} candidates · INR · "
               "Expected and actual are item nets for the comparison. A dash means unknown.")
    st.dataframe(view, hide_index=True, height=min(285, len(view) * 35 + 40))
    with st.container(border=True):
        picked = st.selectbox("Evidence for finding", ids, key=f"picked_{rule}_{state}_{sort}",
                              help="Choose the finding ID to inspect its evidence and explanation.")
        evidence(rows[rows.finding_id == picked].iloc[0], result)


def results(result, demo):
    headline(result)
    download = st.container()
    controls(result.summary)
    finding_browser(result)
    # Streamlit executes the download callable on a separate thread. Capture this run now.
    run_date = st.session_state.run_date
    explanations = dict(st.session_state.get("explanations", {}))
    if "export_error" in st.session_state:
        download.warning(st.session_state.export_error)
    else:
        download.download_button(
            "Download Excel report",
            data=lambda: export.build_report(result, run_date=run_date, demo=demo, explanations=explanations),
            file_name="ProfitLeak-report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            on_click="ignore", icon=":material/download:",
        )
    unresolved = result.summary["unverified_returns"]
    with st.expander(f"UNVERIFIED_RETURN · {len(unresolved)} cases excluded from totals",
                     expanded=bool(unresolved)):
        if unresolved:
            st.write("These deductions lack a verified return link. Review their original posting rows.")
            source_table([r for case in unresolved for r in case["evidence"]])
        else:
            st.caption("No unverified return deductions.")


def main():
    st.set_page_config(page_title="ProfitLeak AI · Reconciliation", page_icon=":material/receipt_long:",
                       layout="wide", initial_sidebar_state="expanded")
    st.html("""
        <style>
        .stMainBlockContainer {padding-top: 4rem; padding-bottom: 3rem;}
        .st-key-summary [data-testid="stColumn"] {
            border-top: 3px solid #00796b;
            background: linear-gradient(145deg,#f2faf8,#fff 72%);
        }
        .st-key-summary [data-testid="stColumn"]:nth-child(2) {
            border-top-color: #ba711c;
            background: linear-gradient(145deg,#fff8ee,#fff 72%);
        }
        .st-key-summary [data-testid="stColumn"]:nth-child(3) {
            border-top-color: #4669a6;
            background: linear-gradient(145deg,#f3f7fe,#fff 72%);
        }
        [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {
            color: #354e59 !important; opacity: 1 !important;
        }
        [data-testid="stMetricValue"] {font-weight: 600; font-variant-numeric: tabular-nums;}
        </style>
    """)
    st.session_state.setdefault("epoch", 0)
    defaults = json.loads((DEMO / "manifest.json").read_bytes())
    public = ex.public_mode()
    if st.session_state.get("public_mode", False) != public:
        clear_result()
        st.session_state.epoch += 1
    st.session_state.public_mode = public
    if public:
        st.info("Public demo, synthetic data only")
    with st.sidebar:
        demo, ready = sidebar(defaults, public)
    with st.container(horizontal=True, vertical_alignment="center"):
        st.title("Settlement review", anchor=False)
        st.space("stretch")
        if demo:
            st.markdown(":green-badge[:material/lock: Local session]")
            st.bottom.markdown(":orange-badge[:material/science: SYNTHETIC DEMO DATA] "
                               "  Fictional INR records for review only.")
        else:
            st.markdown(":blue-badge[:material/upload_file: UPLOADED CSVs]")
    if st.session_state.get("errors"):
        st.error("Validation failed. Correct the following inputs before running again.")
        st.text("\n".join(f"{i}. {msg}" for i, msg in enumerate(st.session_state.errors, 1)))
    elif st.session_state.get("failure"):
        st.error(FAILURE)
    elif "result" in st.session_state:
        results(st.session_state.result, demo)
    elif not ready:
        st.info("Upload all four CSV files in the sidebar to enable reconciliation.")
    else:
        introduction(demo)
    glossary()
    st.divider()
    st.markdown("**What this does not prove**")
    st.caption(export.LIMITATIONS)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        clear_result()
        st.error(FAILURE)
