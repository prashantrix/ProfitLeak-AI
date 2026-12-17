"""D07 export checks use an independent workbook reader and inspect the OOXML package."""
import json
import os
import tempfile
from decimal import Decimal
from io import BytesIO
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree
from zipfile import ZipFile

import pytest
from openpyxl import load_workbook

from engine import export, explain, reconcile
from engine.inputs import BANK, CARD, COLUMNS, LEDGER, ORDERS

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "datasets/synthetic/demo"
GOLDEN = ROOT / "tests/fixtures/golden"
OPTIONS = dict(demo=True, run_date="2026-12-17")
FORMAT = "#,##0.00"


def run(root=DEMO, changes=None):
    files = {name: (root / name).read_bytes() for name in COLUMNS}
    manifest = json.loads((DEMO / "manifest.json").read_bytes())
    if root != DEMO:
        manifest.pop("row_counts", None)
    if changes:
        changes(files)
    return reconcile(files, manifest)


def reopen(result, **kwargs):
    return load_workbook(BytesIO(export.build_report(result, **(OPTIONS | kwargs))), data_only=False)


def records(ws):
    keys = [c.value for c in ws[1]]
    return [dict(zip(keys, row, strict=True)) for row in ws.iter_rows(min_row=2)]


def assert_money(cell, expected):
    if expected is None:
        assert cell.value is None
    else:
        assert cell.data_type == "n" and cell.number_format == FORMAT
        assert Decimal(str(cell.value)) == Decimal(expected)


@pytest.mark.parametrize("root", [GOLDEN, DEMO])
def test_reopened_report(root):
    result = run(root)
    before = result.to_json()
    book = reopen(result)
    assert book.sheetnames == ["Summary", "Findings", "Evidence", "Unverified returns", "Control totals"]
    for ws in book:
        assert ws.freeze_panes == "A2" and ws["A1"].font.bold
        assert all(c.data_type != "f" and c.hyperlink is None for row in ws for c in row)
    s = result.summary
    ctx = s["context"]
    summary = {r[0].value: r[1:] for r in book["Summary"].iter_rows(min_row=2)}
    assert summary["Data source"][0].value == "SYNTHETIC DEMO DATA"
    assert summary["Run date"][0].value == OPTIONS["run_date"]
    assert summary["Fee rate card SHA-256"][0].value == ctx["sha256"][CARD]
    assert summary["What this does not prove"][0].value == export.LIMITATIONS
    for key in ("coverage_start", "coverage_end", "RULES_VERSION", "as_of"):
        assert summary[key][0].value == ctx[key]
    for key in ("amount_tolerance", "return_allowance"):
        assert_money(summary[key][0], ctx[key])
    assert_money(summary["Overcharges"][0], s["overcharges"])
    assert_money(summary["Unpaid exposure pending review"][0], s["unpaid_exposure_pending_review"])
    assert summary["Absence check complete"][0].value == "Yes"
    assert summary["UNVERIFIED_RETURN"][0].value == s["unverified_return_count"]
    findings = records(book["Findings"])
    evidence = records(book["Evidence"])
    sources = iter(evidence)
    source_lines = {}
    for f, row in zip(result.findings.to_dict("records"), findings, strict=True):
        for k in ("finding_id", "order_item_id", "RULES_VERSION", "evidence_state"):
            assert row[k].value == f[k]
        assert row["rule"].value == f["rule_id"]
        for key in ("expected", "actual", "delta"):
            assert_money(row[key], f[key])
        assert row["explanation_source"].value == "Rule-based"
        assert row["explanation"].alignment.wrap_text
        assert explain.rule_based(f)["summary"] in row["explanation"].value
        assert "Hypothesis" in row["explanation"].value and row["review_checks"].value
        if f["absence_query"]:
            assert "0 matches" in row["absence_query"].value
        for i, src in enumerate(f["evidence"], 1):
            fields = src["fields"]
            if src["file"] == LEDGER:
                is_return = fields["entry_type"] in {"RETURN_DEDUCTION", "REFUND"}
                if f["rule_id"] == "REC-006":
                    if not is_return or fields["return_id"] != f["return_id"]:
                        continue
                elif is_return:
                    continue
            link = next(sources)
            assert link["finding_id"].value == f["finding_id"]
            assert link["evidence_id"].value == f"E{i}"
            key = (src["file"], src["row"])
            assert (link["file"].value, link["csv_row"].value) == key
            line = link["source_line"].value
            assert line == source_lines.setdefault(key, line)
            e = evidence[line - 2]
            assert (e["file"].value, e["csv_row"].value) == key
            for key, value in src["fields"].items():
                if key in ("amount", "shipping_fee", "item_proceeds", "commission_percent"):
                    assert_money(e[key], value)
                else:
                    assert e[key].value == (value or None)
    assert next(sources, None) is None
    for i, rule in enumerate(("REC-001", "REC-002", "REC-006")):
        selected = [r for r in findings if r["rule"].value == rule]
        assert len(selected) == summary[rule][0].value == s["by_rule"][rule]
        # REC-001 has no actual payment or delta. Its exposure is expected net.
        if rule == "REC-001":
            assert sum(Decimal(str(r["expected"].value)) for r in selected) == s["unpaid_exposure_pending_review"]
        else:
            total = sum(Decimal(str(r["delta"].value)) for r in selected)
            assert total == s["overcharges_by_rule"][rule]
            assert_money(summary["Overcharges"][i], total)
    controls = records(book["Control totals"])
    for name, counts in s["counts"].items():
        row = next(r for r in controls if r["file_or_id"].value == name)
        assert summary[name][0].value == counts["loaded"]
        assert {k: row[k].value for k in counts} == counts
        assert counts["loaded"] == counts["used"] + counts["duplicate_export"] + counts["quarantined"]
    payouts = {r["file_or_id"].value: r for r in controls if r["section"].value == "Payout"}
    assert payouts.keys() == s["payouts"].keys()
    for ref, item in s["payouts"].items():
        for key in ("ledger", "bank"):
            assert_money(payouts[ref][key], item[key])
    total = next(r for r in controls if r["section"].value == "Total")
    for key in ("ledger", "bank"):
        assert_money(total[key], s[key + "_total"])
    assert result.to_json() == before


def unverified(files):
    files[LEDGER] = files[LEDGER].replace(b"RETURN_DEDUCTION,-20.00,INR,R3",
                                         b"RETURN_DEDUCTION,-20.00,INR,")


def test_excluded_debits():
    result = run(GOLDEN, unverified)
    rows = records(reopen(result, demo=False)["Unverified returns"])
    debits = [r for case in result.summary["unverified_returns"] for r in case["debit_rows"]]
    assert len(rows) == len(debits) == 2
    for row, debit in zip(rows, debits, strict=True):
        assert row["classification"].value == "UNVERIFIED_RETURN"
        assert row["entry_id"].value == debit["fields"]["entry_id"]
        assert_money(row["amount"], debit["fields"]["amount"])


def test_zero_findings():
    def clean(files):
        files[ORDERS] = files[ORDERS].replace(b"DELIVERED", b"CANCELLED", 1)
        files[LEDGER] = files[LEDGER].replace(b"-25.00", b"-20.00", 1)
        files[LEDGER] = b"\n".join(r for r in files[LEDGER].splitlines() if not r.startswith(b"E09,")) + b"\n"
        files[BANK] = files[BANK].replace(b"300.00", b"325.00", 1)
    book = reopen(run(GOLDEN, clean), demo=False)
    for name in ("Findings", "Evidence", "Unverified returns"):
        assert book[name].max_row == 2 and book[name]["A2"].value == "none"


def test_uploaded_text_unmatched_entry_and_missing_credit():
    def alter(files):
        files[ORDERS] = files[ORDERS].replace(b"O1,G01,", b"=1+1,@SUM(A1),")
        files[LEDGER] += b"\n" if not files[LEDGER].endswith(b"\n") else b""
        files[LEDGER] += b"+1+1,-2+3,2026-08-12,UNKNOWN,SALE,7.03,INR,\n"

    result = run(GOLDEN, alter)
    book = reopen(result, demo=False)
    assert "DEMO" not in book["Summary"]["B2"].value
    evidence = records(book["Evidence"])
    assert any(e["order_id"].value == "'=1+1" and e["order_item_id"].value == "'@SUM(A1)"
               for e in evidence)
    controls = records(book["Control totals"])
    assert any(r["section"].value == "Unmatched entry" and r["file_or_id"].value == "'+1+1"
               for r in controls)
    row = next(r for r in controls if r["file_or_id"].value == "'-2+3")
    assert_money(row["ledger"], Decimal("7.03"))
    assert row["bank"].value is None and row["status"].value == "UNMATCHED"


def test_excel_precision_boundary():
    def proceeds(amount):
        def alter(files):
            files[ORDERS] = files[ORDERS].replace(b"200.00,INR", amount + b",INR", 1)
        return run(GOLDEN, alter)

    safe = proceeds(b"9999999999999.99")
    book = reopen(safe)
    assert_money(records(book["Evidence"])[0]["item_proceeds"], Decimal("9999999999999.99"))
    assert_money(book["Summary"]["B6"], safe.summary["unpaid_exposure_pending_review"])
    for amount in (b"99999999999999.99", b"999999999999999.99"):
        with patch("engine.export.Workbook") as workbook, pytest.raises(export.ExportLimit, match="15 significant"):
            export.build_report(proceeds(amount), **OPTIONS)
        workbook.assert_not_called()


def test_unsafe_aggregate_blocks_export():
    def alter(files):
        files[BANK] = files[BANK].replace(b"300.00", b"900000000000000.00", 1)

    result = run(GOLDEN, alter)
    with pytest.raises(export.ExportLimit, match="Control totals.*bank"):
        reopen(result)


def test_wrong_evidence_hash_cannot_supply_guidance():
    result = run(GOLDEN)
    f = result.findings.iloc[0].to_dict()
    stale = {(f["finding_id"], "old-hash"): {"source": "AI-assisted, validated"}}
    assert records(reopen(result, explanations=stale)["Findings"])[0]["explanation_source"].value == "Rule-based"


def check_package(raw):
    with ZipFile(BytesIO(raw)) as package:
        for name in package.namelist():
            assert not any(k in name.lower() for k in ("externallink", "vba", "macro", ".bin"))
            if name.endswith((".xml", ".rels")):
                xml = package.read(name)
                assert b"macroEnabled" not in xml
                for element in ElementTree.fromstring(xml).iter():
                    assert element.tag.split("}")[-1] not in {"f", "hyperlink", "externalReference"}
                    assert element.get("TargetMode") != "External"


@pytest.mark.parametrize("attack", ['=HYPERLINK("http://x","y")', "+1+1", "-2+3", "@SUM(A1)",
                                    "\tleading", "\rleading", "a\x01b"])
def test_all_text_cells(attack):
    # Exercise the actual cell boundary on every populated text field, including guidance.
    seen = set()
    original = export._write

    def inject(cell, value):
        if isinstance(value, str) and value:
            seen.add((cell.parent.title, cell.coordinate))
            value = attack
        original(cell, value)

    with patch.object(export, "_write", inject):
        raw = export.build_report(run(GOLDEN, unverified), **OPTIONS)
    check_package(raw)
    book = load_workbook(BytesIO(raw))
    assert {title for title, _ in seen} == set(book.sheetnames)
    for title, coordinate in seen:
        cell = book[title][coordinate]
        assert cell.data_type == "s" and isinstance(cell.value, str)
        assert not cell.value.startswith(("=", "+", "-", "@", "\t", "\r"))
        assert "\x01" not in cell.value


def test_repeat_memory_only(tmp_path, monkeypatch):
    def snapshot(root):
        seen = {}
        for base, dirs, names in os.walk(root):
            dirs[:] = [d for d in dirs if d not in {".git", ".pytest_cache", ".venv", ".venv-d01"}]
            for name in dirs + names:
                path = Path(base) / name
                seen[path] = path.stat().st_mtime_ns
        return seen

    result = run()
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    before = snapshot(ROOT), snapshot(tmp_path)
    with patch("openpyxl.worksheet._writer.create_temporary_file", side_effect=AssertionError), \
            patch("builtins.open", side_effect=AssertionError):
        a = export.build_report(result, **OPTIONS)
        b = export.build_report(result, **OPTIONS)
    assert (snapshot(ROOT), snapshot(tmp_path)) == before
    check_package(a)
    assert [list(ws.values) for ws in load_workbook(BytesIO(a))] == [
        list(ws.values) for ws in load_workbook(BytesIO(b))]


def test_incomplete_absence_withholds_exposure():
    def missing_key(files):
        files[LEDGER] = files[LEDGER].rstrip(b"\r\n") + (
            b"\nE101,SYNTHETIC-P1,2026-08-12,,SALE,10.00,INR,\n"
        )

    result = run(GOLDEN, missing_key)
    assert result.summary["absence_check_incomplete"]
    rows = list(reopen(result, demo=False)["Summary"].values)
    values = {key: value for key, value, *_ in rows}
    assert values["Absence check complete"] == "No"
    assert values["Unpaid exposure pending review"] == "not determined"
    assert values["INSUFFICIENT"] == result.summary["by_status"]["INSUFFICIENT"] == 2
    issue = next(i for i in result.summary["issues"] if i["kind"] == "quarantined")
    assert f"{LEDGER} row {issue['row']}" in values["Quarantined"]
    assert issue["reason"] in values["Quarantined"]
    assert "order_item_id" in values["Quarantined"]


def test_all_item_controls_and_links():
    result = run(GOLDEN)
    rows = records(reopen(result)["Control totals"])
    items = [r for r in rows if r["section"].value == "Item"]
    links = [r for r in rows if r["section"].value == "Item entry"]
    assert len(items) == len(result.items)
    assert {r["file_or_id"].value for r in items} == set(result.items)
    assert result.items["G07"]["status"] == "MATCHED"
    assert any(item["status"] in {"PENDING_COVERAGE", "INSUFFICIENT", "UNKNOWN_EXPECTED"}
               for item in result.items.values())
    for row in items:
        key = row["file_or_id"].value
        item = result.items[key]
        assert row["status"].value == item["status"]
        for field in ("expected", "actual", "delta"):
            assert_money(row[field], item[field])
    assert [(r["file_or_id"].value, r["entry_id"].value) for r in links] == [
        (key, entry) for key, item in result.items.items() for entry in item["entries"]]
    assert all(r[k].value is None for r in links for k in ("expected", "actual", "delta"))


def test_many_returns_are_scoped_before_cell_creation():
    def many(files):
        header = files[LEDGER].splitlines()[0]
        files[LEDGER] = header + b"\n" + b"".join(
            (f"F{i},SYNTHETIC-P1,2026-08-12,G03,REFUND,-10.00,INR,V{i}\n"
             f"D{i},SYNTHETIC-P1,2026-08-12,G03,RETURN_DEDUCTION,-40.00,INR,V{i}\n").encode()
            for i in range(725)
        )

    result = run(GOLDEN, many)
    findings = result.findings[result.findings.rule_id == "REC-006"].to_dict("records")
    assert len(findings) == 725
    assert sum(len(f["evidence"]) for f in findings) == 1_051_975
    links = list(export._evidence(findings))
    assert len(links) == 725 * 3
    assert len({row[5] for row in links}) == 1451  # One shared order plus 1,450 postings.
    for i, f in enumerate(findings):
        group = links[i * 3:i * 3 + 3]
        assert {row[0] for row in group} == {f["finding_id"]}
        assert {row[3] for row in group} == {"RETURNED_PARTIAL", "REFUND", "RETURN_DEDUCTION"}
        assert {row[6 + export.SOURCE_FIELDS.index("return_id")] for row in group
                if row[1] == LEDGER} == {f["return_id"]}
    with patch("engine.export.Workbook") as workbook:
        export.preflight(result, **OPTIONS)
        workbook.assert_not_called()


def test_sheet_limit_includes_header_and_blocks_before_cells():
    from itertools import repeat

    assert export.MAX_SHEET_ROWS == 1_048_576
    result = run(GOLDEN)
    with patch("engine.export._evidence", return_value=repeat((), export.MAX_SHEET_ROWS)), \
            patch("engine.export.Workbook") as workbook, \
            pytest.raises(export.ExportLimit, match="Evidence.*1,048,576"):
        export.build_report(result, **OPTIONS)
    workbook.assert_not_called()


@pytest.mark.parametrize("amounts", [("20.00",), ("-40.00", "20.00")], ids=["credit", "mixed"])
def test_unverified_signed_evidence(amounts):
    def alter(files):
        files[LEDGER] = files[LEDGER].rstrip(b"\r\n") + b"\n" + b"".join(
            f"UR{i},SYNTHETIC-P1,2026-08-12,G03,RETURN_DEDUCTION,{value},INR,NOREFUND\n".encode()
            for i, value in enumerate(amounts)
        )

    baseline = run(GOLDEN).summary
    result = run(GOLDEN, alter)
    assert result.summary["unverified_return_count"] == 1
    for key in ("by_rule", "overcharges", "unpaid_exposure_pending_review"):
        assert result.summary[key] == baseline[key]
    case = result.summary["unverified_returns"][0]
    rows = records(reopen(result)["Unverified returns"])
    assert len(rows) == len(amounts)
    assert {row["case_id"].value for row in rows} == {"UR-000001"}
    for row, src in zip(rows, case["evidence"], strict=True):
        assert row["entry_id"].value == src["fields"]["entry_id"]
        assert row["csv_row"].value == src["row"]
        assert row["exclusion_reason"].value == case["reason"]
        amount = Decimal(src["fields"]["amount"])
        assert_money(row["amount"], amount)
        assert row["movement"].value == ("DEBIT" if amount < 0 else "OFFSET")


def test_split_payout_transaction_links():
    def split(files):
        files[BANK] = files[BANK].splitlines()[0] + b"\n" + b"".join(
            f"TXN{i:05},2026-08-13,0.10,INR,SYNTHETIC-P1,Test\n".encode() for i in range(4096)
        )

    result = run(GOLDEN, split)
    payout = result.summary["payouts"]["SYNTHETIC-P1"]
    controls = records(reopen(result)["Control totals"])
    rows = [row for row in controls if row["file_or_id"].value == "SYNTHETIC-P1"]
    total, *links = rows
    assert total["section"].value == "Payout" and total["transaction_id"].value is None
    assert_money(total["ledger"], payout["ledger"])
    assert_money(total["bank"], Decimal("409.60"))
    assert len(links) == 4096
    assert [r["transaction_id"].value for r in links] == payout["transactions"]
    assert all(r["section"].value == "Bank transaction" and r["ledger"].value is None
               and r["bank"].value is None for r in links)


def test_reversible_identifiers_through_csv():
    def alter(files):
        files[ORDERS] = files[ORDERS].replace(b"O1,G01,", b"=X,G01,").replace(b"O1,G02,", b"'=X,G02,")
        files[BANK] = files[BANK].replace(b"B1,", b"A\x01B,").replace(b"B2,", b"A\\u0001B,")

    result = run(GOLDEN, alter)
    raw = export.build_report(result, **OPTIONS)
    check_package(raw)
    book = load_workbook(BytesIO(raw))
    orders = {row["order_id"].value for row in records(book["Evidence"]) if row["file"].value == ORDERS}
    assert {"'=X", "''=X"} <= orders
    links = [row["transaction_id"] for row in records(book["Control totals"])
             if row["section"].value == "Bank transaction"]
    assert {r"A\u0001B", r"A\\u0001B"} <= {cell.value for cell in links}
    assert all(cell.data_type == "s" for cell in links)
    assert all(cell.data_type != "f" for ws in book for row in ws for cell in row)
