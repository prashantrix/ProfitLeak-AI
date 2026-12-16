"""Synthetic inputs. Expected results are read only after reconciliation."""
import csv
import json
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pandas as pd
import pytest

from engine import CSVValidationError, reconcile

GOLD = Path("tests/fixtures/golden")
DEMO = Path("datasets/synthetic/demo")
ORDERS, LEDGER, BANK, CARD = ("orders.csv", "settlements.csv", "bank_transactions.csv", "fee_rate_card.csv")


@pytest.fixture
def files():
    return {name: (GOLD / name).read_bytes() for name in (ORDERS, LEDGER, BANK, CARD)}


def run(files, **options):
    # golden.md specifies the same calendar, pricing and tolerance as demo.
    manifest = json.loads((DEMO / "manifest.json").read_text())
    settings = {k: manifest[k] for k in ("coverage_start", "coverage_end", "as_of",
                                        "RULES_VERSION", "amount_tolerance", "return_allowance")}
    return reconcile(files, settings | options)


def test_golden(files):
    result = run(files)
    report = json.loads(result.to_json())
    truth = json.loads((GOLD / "expected.json").read_text())
    assert report["anomalies"] == truth["anomalies"]
    assert isinstance(result.findings, pd.DataFrame)
    missing, fee, duplicate = result.findings.to_dict("records")
    assert missing["expected_net"] == missing["expected"] == Decimal("170.00")
    assert missing["actual"] is missing["delta"] is None
    assert missing["absence_query"] == {
        "file": LEDGER, "filter": {"order_item_id": "G01", "entry_type": "SALE"},
        "coverage": ["2026-08-01", "2026-11-01"], "matches": 0,
    }
    assert fee["expected_fee"] == Decimal("20.00")
    assert fee["actual_fee"] == Decimal("25.00")
    assert {r["file"] for r in fee["evidence"]} == {ORDERS, LEDGER, CARD}
    assert duplicate["return_id"] == "R3"
    assert {r["fields"].get("entry_id") for r in duplicate["evidence"]} >= {"E07", "E08", "E09"}
    for f in (missing, fee, duplicate):
        assert f["RULES_VERSION"] == truth["RULES_VERSION"]
        assert f["evidence_state"] == "SUPPORTED"
        for row in f["evidence"]:
            source = files[row["file"]].decode().splitlines()
            assert row["fields"] == dict(zip(source[0].split(","), source[row["row"]-1].split(",")))
    s = report["summary"]
    assert s["overcharges"] == truth["known_positive_anomaly_delta"] == "25.00"
    assert s["unpaid_exposure_pending_review"] == "170.00"
    assert s["overcharges_by_rule"] == {"REC-002": "5.00", "REC-006": "20.00"}
    assert not s["overlap_items"] and not s["unverified_returns"]
    assert s["ledger_total"] == s["bank_total"] == truth["bank_total"]
    assert {p: v["ledger"] for p, v in s["payouts"].items()} == truth["payouts"]
    assert all(p["status"] == "BALANCED" for p in s["payouts"].values())
    assert s["payouts"]["SYNTHETIC-P1"]["transactions"] == ["B1", "B2"]
    assert s["counts"][LEDGER] == dict(loaded=35, used=34, duplicate_export=1, quarantined=0)
    assert s["issues"][0]["id"] == "E18"
    items = report["items"]
    assert {k: [v["expected"], v["actual"], v["delta"]] for k, v in items.items()} == truth["items"]
    for key in ("RULES_VERSION", "coverage_start", "coverage_end", "as_of",
                "amount_tolerance", "return_allowance"):
        assert s["context"][key] == truth[key]
    assert truth["columns"] == ["expected_amount", "actual_amount", "delta"]
    assert truth["notice"] == "SYNTHETIC SynthMart India, hand-calculated, INR"
    assert items["G04"]["status"] == "PENDING"
    assert items["G06"]["verified_return_ids"] == ["R6A", "R6B"]
    assert items["G08"]["status"] == "WITHIN_TOLERANCE"
    assert items["G09"]["status"] == "UNKNOWN_EXPECTED"
    assert items["G10"]["status"] == "OVERPAYMENT"
    assert items["G05"]["status"] == "PENDING_COVERAGE"
    assert golden_projection(report, files) == truth


def golden_projection(report, files):
    """Express the richer run in the hand-written fixture's vocabulary.

    Control descriptions belong to this test adapter. No labels enter the engine.
    """
    summary, items = report["summary"], report["items"]
    context = summary["context"]
    controls = []
    repeats = {r["order_item_id"]: r["id"] for r in summary["issues"] if r["kind"] == "duplicate_export"}
    for key, item in items.items():
        status = item["status"]
        details = {}
        if status == "PENDING":
            kind, reason = "pending", "Not delivered."
        elif status == "PENDING_COVERAGE":
            kind, reason = "outside_coverage", "November delivery outside the statement."
            assert item["eligibility_date"].startswith("2026-11")
        elif len(item.get("verified_return_ids", [])) == 2 and item["delta"] == "0.00":
            kind, reason = "two_returns", "One permitted charge per distinct refund."
            details["return_ids"] = item["verified_return_ids"]
        elif key in repeats:
            kind, reason = "export_repeat", "Same posting exported twice."
            details["entry_id"] = repeats[key]
        elif status == "WITHIN_TOLERANCE":
            assert item["delta"] == context["amount_tolerance"]
            kind, reason = "within_tolerance", "Exactly at tolerance."
        elif status == "UNKNOWN_EXPECTED":
            kind, reason = "unknown_category", "No independent rate."
            details["expected_amount"] = item["expected"]
        elif status == "OVERPAYMENT":
            kind, reason = "overpayment", "Above expected, no leakage."
            details.update(expected_amount=item["expected"], actual_amount=item["actual"], delta=item["delta"])
        else:
            continue
        controls.append(dict(type=kind, order_item_id=key, reason=reason, **details))
    postings = {r["payout_id"]: date.fromisoformat(r["settlement_date"])
                for r in csv.DictReader(files[LEDGER].decode().splitlines())}
    credits = {r["txn_id"]: date.fromisoformat(r["txn_date"])
               for r in csv.DictReader(files[BANK].decode().splitlines())}
    for ref, payout in summary["payouts"].items():
        txns = payout["transactions"]
        short = ref.removeprefix("SYNTHETIC-")
        if len(txns) == 2:
            controls.append(dict(type="split_credit", payout_id=ref,
                                 reason=f"{txns[0]} and {txns[1]} fully cover {short}."))
        elif credits[txns[0]] - postings[ref] == timedelta(days=5):
            controls.append(dict(type="delayed_credit", payout_id=ref,
                                 reason=f"{txns[0]} fully covers {short} five days later."))
    return {
        **{k: context[k] for k in ("RULES_VERSION", "coverage_start", "coverage_end", "as_of",
                                   "amount_tolerance", "return_allowance")},
        "notice": "SYNTHETIC SynthMart India, hand-calculated, INR",
        "columns": ["expected_amount", "actual_amount", "delta"],
        "items": {k: [v["expected"], v["actual"], v["delta"]] for k, v in items.items()},
        "anomalies": report["anomalies"], "controls": controls,
        "payouts": {k: v["ledger"] for k, v in summary["payouts"].items()},
        "bank_total": summary["bank_total"], "known_positive_anomaly_delta": summary["overcharges"],
    }


@pytest.mark.parametrize("day,eligible,due", [(7, True, False), (8, True, False),
                                            (14, True, False), (15, True, True), (6, False, False)])
def test_timing(files, day, eligible, due):
    observed = date(2026, 8, 3) + timedelta(days=day)
    result = run(files, as_of=observed.isoformat())
    assert result.items["G01"]["eligible"] is eligible
    assert ("G01" in result.findings.order_item_id.values) is due


@pytest.mark.parametrize("end,due", [("2026-08-16", False), ("2026-08-17", False),
                                     ("2026-08-18", True)])
def test_coverage(files, end, due):
    item = run(files, coverage_end=end).items["G01"]
    assert item["status"] == ("MISSING_SETTLEMENT" if due else "PENDING_COVERAGE")


@pytest.mark.parametrize("status", [b"CANCELLED", b"PENDING", b"RETURNED_FULL", b"RETURNED_PARTIAL"])
def test_lifecycle(files, status):
    files[ORDERS] = files[ORDERS].replace(b"DELIVERED", status, 1)
    assert "G01" not in run(files).findings.order_item_id.values


@pytest.mark.parametrize("amount,status", [("21.00", "WITHIN_TOLERANCE"), ("21.01", "UNDERPAYMENT"),
                                            ("19.00", "WITHIN_TOLERANCE"), ("18.99", "OVERPAYMENT")])
def test_tolerance(files, amount, status):
    files[LEDGER] = files[LEDGER].replace(b"-25.00", ("-" + amount).encode(), 1)
    result = run(files)
    assert result.items["G02"]["status"] == status
    assert result.summary["overcharges_by_rule"]["REC-002"] == (
        Decimal("1.01") if status == "UNDERPAYMENT" else 0)


@pytest.mark.parametrize("proceeds,commission", [("200.04", "20.00"), ("200.05", "20.01"), ("200.06", "20.01")])
def test_rounding(files, proceeds, commission):
    files[ORDERS] = files[ORDERS].replace(b"200.00", proceeds.encode(), 1)
    assert run(files).items["G01"]["expected"] == Decimal(proceeds) - Decimal(commission) - 10


def test_separate_shipping(files):
    files[LEDGER] = files[LEDGER].replace(b"-10.00", b"-11.01", 1)
    result = run(files)
    assert list(result.findings.component) == ["SALE", "COMMISSION_FEE", "SHIPPING_FEE", "RETURN_DEDUCTION"]
    assert result.findings.finding_id.is_unique
    assert result.summary["overcharges"] == Decimal("26.01")
    assert result.summary["shipping_overcharges"] == Decimal("1.01")


def test_ambiguous_rate(files):
    files[CARD] += files[CARD].splitlines()[1] + b"\n"
    result = run(files)
    assert list(result.findings.rule_id) == ["REC-006"]
    assert result.items["G01"]["status"] == "UNKNOWN_EXPECTED"


def test_conflict(files):
    files[LEDGER] += files[LEDGER].splitlines()[1].replace(b"200.00", b"201.00") + b"\n"
    result = run(files)
    assert result.summary["counts"][LEDGER] == dict(loaded=36, used=33, duplicate_export=1, quarantined=2)
    assert len([x for x in result.summary["issues"] if x["id"] == "E01"]) == 2
    assert result.items["G02"]["status"] == "INSUFFICIENT"
    assert list(result.findings.order_item_id) == ["G01", "G03"]


@pytest.mark.parametrize("file,old,bad", [
    (LEDGER, b"200.00", b"NaN"), (ORDERS, b"INR", b"USD"), (BANK, b"300.00", b"=3*100"),
    (ORDERS, b"2026-08-03", b"2026-02-30"), (LEDGER, b"200.00", b"1e10"),
])
def test_invalid_value_blocks_run(files, file, old, bad):
    files[file] = files[file].replace(old, bad, 1)
    with pytest.raises(CSVValidationError) as exc:
        run(files)
    column = {b"USD": "currency", b"2026-02-30": "delivery_date"}.get(bad, "amount")
    assert str(exc.value).startswith(f"{file}, row 2, column {column}:")
    assert len(exc.value.messages) == 1


@pytest.mark.parametrize("file,key", [(LEDGER, b"E01"), (ORDERS, b"O1"), (BANK, b"B1")])
def test_quarantine(files, file, key):
    files[file] = files[file].replace(key + b",", b",", 1)
    result = run(files)
    assert result.summary["counts"][file]["quarantined"] == 1
    for c in result.summary["counts"].values():
        assert c["loaded"] == c["used"] + c["quarantined"] + c["duplicate_export"]
    if file == LEDGER:
        assert "G02" not in result.findings.order_item_id.values


@pytest.mark.parametrize("bad", [b"", b"\xff", b"order_id\nX", b"\x00", b",extraneous"])
def test_corrupt(files, bad):
    files[ORDERS] = files[ORDERS] + bad if bad == b",extraneous" else bad
    with pytest.raises(ValueError):
        run(files)


def test_bank_reference(files):
    files[BANK] = files[BANK].replace(b"SYNTHETIC-P3", b"P3+P2")
    payouts = run(files).summary["payouts"]
    assert payouts["SYNTHETIC-P3"]["status"] == payouts["P3+P2"]["status"] == "UNMATCHED"


def test_demo_rerun():
    files = {name: (DEMO / name).read_bytes() for name in (ORDERS, LEDGER, BANK, CARD)}
    manifest = json.loads((DEMO / "manifest.json").read_text())
    first, second = reconcile(files, manifest), reconcile(files, manifest)
    assert first.to_json() == second.to_json()
    pd.testing.assert_frame_equal(first.findings, second.findings)
    assert first.findings.finding_id.is_unique
    assert first.summary["ledger_total"] == first.summary["bank_total"]


def test_incomplete_export(files):
    result = run(files, row_counts={LEDGER: 36})
    assert result.summary["absence_check_incomplete"]
    assert result.items["G01"]["status"] == "INSUFFICIENT"
    assert result.summary["unpaid_exposure_pending_review"] == 0
    assert list(result.findings.order_item_id) == ["G02", "G03"]
    files[LEDGER] = files[LEDGER].splitlines()[0] + b"\n"
    with pytest.raises(ValueError, match="no records"):
        run(files)


def test_rate_switch_and_gap(files):
    files[CARD] = files[CARD].replace(b"2027-01-01", b"2026-08-03")
    assert run(files).items["G01"]["status"] == "UNKNOWN_EXPECTED"
    files[CARD] += b"SYNTHETIC-Standard,2026-08-03,2027-01-01,12.00,20.00\n"
    assert run(files).items["G01"]["expected"] == Decimal("156.00")


def test_split_fee(files):
    line = files[LEDGER].splitlines()[2]
    files[LEDGER] = files[LEDGER].replace(line, line.replace(b"-25.00", b"-15.00"))
    files[LEDGER] += line.replace(b"E02", b"E35").replace(b"-25.00", b"-10.00") + b"\n"
    result = run(files)
    assert result.items["G02"]["delta"] == Decimal("5.00")
    assert result.summary["ledger_total"] == result.summary["bank_total"]


def test_evaluator_reports_unexpected_shipping_and_missed_plant(files):
    from scripts.evaluate_engine import score

    files[LEDGER] = files[LEDGER].replace(b"-25.00", b"-20.00", 1)
    files[LEDGER] = files[LEDGER].replace(b"-10.00", b"-15.00", 1)
    result = run(files)
    lines, errors = score(result, json.loads((GOLD / "expected.json").read_text()))
    assert any(line.startswith("REC-002 0 1 1 ") for line in lines)
    assert "unexpected REC-002:G02:SHIPPING_FEE" in errors
    assert "missed REC-002 G02" in errors


def test_rule_version_and_currency_precision(files):
    with pytest.raises(ValueError):
        run(files, RULES_VERSION="unknown")
    with pytest.raises(ValueError):
        run(files, amount_tolerance="1.001")
    with pytest.raises(ValueError):
        run(files, coverage_end="2026-08-01")


def test_unassigned_sale_cannot_prove_absence(files):
    files[LEDGER] = files[LEDGER].replace(b",G02,SALE", b",,SALE", 1)
    result = run(files)
    assert result.summary["absence_check_incomplete"]
    assert list(result.findings.order_item_id) == ["G03"]


def set_debits(files, *amounts):
    lines = files[LEDGER].splitlines()
    template = lines[8].decode()
    lines[8:10] = [template.replace("E08", f"D{i}").replace("-20.00", amount).encode()
                   for i, amount in enumerate(amounts)]
    files[LEDGER] = b"\n".join(lines) + b"\n"


@pytest.mark.parametrize("amounts,excess", [
    (["-20.00"], None), (["-20.01"], None), (["-21.00"], None),
    (["-21.01"], "1.01"), (["-40.00"], "20.00"),
    (["-10.00", "-5.00", "-5.00"], None),
    (["-20.00", "-20.00", "-20.00"], "40.00"),
    (["-20.00", "-20.00", "20.00"], None),
])
def test_return_boundaries(files, amounts, excess):
    set_debits(files, *amounts)
    result = run(files)
    returns = result.findings[result.findings.rule_id == "REC-006"]
    assert list(returns.delta) == ([] if excess is None else [Decimal(excess)])
    assert result.summary["overcharges"] == Decimal("5.00") + Decimal(excess or "0")
    if excess:
        rows = returns.iloc[0].evidence
        assert sum(r["fields"].get("entry_type") == "RETURN_DEDUCTION" for r in rows) == len(amounts)


def test_repeated_debit(files):
    set_debits(files, "-20.00")
    files[LEDGER] += files[LEDGER].splitlines()[8] + b"\n"
    result = run(files)
    assert result.summary["counts"][LEDGER]["duplicate_export"] == 2
    assert result.summary["by_rule"]["REC-006"] == 0


@pytest.mark.parametrize("before,after,groups", [
    (b"RETURNED_PARTIAL", b"DELIVERED", 1),
    (b"REFUND,-50.00,INR,R3", b"REFUND,-50.00,INR,RX", 1),
    (b"G03,REFUND", b"G06,REFUND", 1),
    (b"RETURN_DEDUCTION,-20.00,INR,R3", b"RETURN_DEDUCTION,-20.00,INR,", 2),
    (b"G03,RETURN_DEDUCTION", b"ORPHAN,RETURN_DEDUCTION", 1),
])
def test_unverified_returns(files, before, after, groups):
    files[LEDGER] = files[LEDGER].replace(before, after)
    files[ORDERS] = files[ORDERS].replace(before, after, 1)
    result = run(files)
    s = result.summary
    assert s["unverified_return_count"] == len(s["unverified_returns"]) == groups
    assert s["unverified_debit_count"] == 2
    assert s["overcharges"] == Decimal("5.00") and s["by_rule"]["REC-006"] == 0
    assert all(e["classification"] == "UNVERIFIED_RETURN" and e["evidence_state"] == "PARTIAL"
               for e in s["unverified_returns"])
    assert [(row["file"], row["row"], row["fields"]["entry_id"])
            for e in s["unverified_returns"] for row in e["debit_rows"]] == [
                (LEDGER, 9, "E08"), (LEDGER, 10, "E09")]


def test_return_config_full_and_overlap(files):
    files[ORDERS] = files[ORDERS].replace(b"RETURNED_PARTIAL", b"RETURNED_FULL", 1)
    files[LEDGER] = files[LEDGER].replace(b"-30.00", b"-35.00", 1)
    result = run(files)
    assert result.summary["overlap_items"] == ["G03"]
    assert result.summary["overcharges"] == Decimal("30.00")  # 5 + (5 fee + 20 return)
    assert result.items["G03"]["delta"] == Decimal("25.00")
    assert run(files, return_allowance="39.00").summary["by_rule"]["REC-006"] == 0
    assert run(files, amount_tolerance="20.00").summary["by_rule"]["REC-006"] == 0
    with pytest.raises(ValueError):
        run(files, return_allowance="-1.00")


def test_two_overcharged_returns_on_same_item(files):
    files[LEDGER] = files[LEDGER].replace(b"-20.00,INR,R6", b"-23.00,INR,R6")
    result = run(files)
    hits = result.findings[result.findings.order_item_id == "G06"]
    assert list(hits.return_id) == ["R6A", "R6B"] and hits.finding_id.is_unique
    assert result.summary["overcharges"] == Decimal("31.00")


def test_demo_labels_and_controls():
    from scripts.evaluate_engine import score
    files = {name: (DEMO / name).read_bytes() for name in (ORDERS, LEDGER, BANK, CARD)}
    result = reconcile(files, json.loads((DEMO / "manifest.json").read_text()))
    truth = json.loads((DEMO / "ground_truth.json").read_text())
    assert score(result, truth)[1] == []
    assert result.summary["by_rule"] == {"REC-001": 12, "REC-002": 15, "REC-006": 8}
    assert result.summary["overcharges"] == Decimal("303.32")
    assert result.summary["unpaid_exposure_pending_review"] == Decimal("27056.77")
    assert not result.summary["overlap_items"]
    for kind, count in (("two_returns", 6), ("export_repeat", 5)):
        controls = {c["order_item_id"] for c in truth["controls"] if c["type"] == kind}
        assert len(controls) == count and controls.isdisjoint(result.findings.order_item_id)
