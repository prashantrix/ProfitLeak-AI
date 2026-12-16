"""D02 synthetic inputs. Expected results are read only after reconciliation."""
import json
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pandas as pd
import pytest

from engine import reconcile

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
                                        "RULES_VERSION", "amount_tolerance")}
    return reconcile(files, settings | options)


def test_golden(files):
    result = run(files)
    report = json.loads(result.to_json())
    truth = json.loads((GOLD / "expected.json").read_text())
    expected = [a for a in truth["anomalies"] if a["rule_id"] in {"REC-001", "REC-002"}]
    assert report["anomalies"] == expected
    assert isinstance(result.findings, pd.DataFrame)
    missing, fee = result.findings.to_dict("records")
    assert missing["expected_net"] == missing["expected"] == Decimal("170.00")
    assert missing["actual"] is missing["delta"] is None
    assert missing["absence_query"] == {
        "file": LEDGER, "filter": {"order_item_id": "G01", "entry_type": "SALE"},
        "coverage": ["2026-08-01", "2026-11-01"], "matches": 0,
    }
    assert fee["expected_fee"] == Decimal("20.00")
    assert fee["actual_fee"] == Decimal("25.00")
    assert {r["file"] for r in fee["evidence"]} == {ORDERS, LEDGER, CARD}
    for f in (missing, fee):
        assert f["RULES_VERSION"] == truth["RULES_VERSION"]
        assert f["evidence_state"] == "SUPPORTED"
        for row in f["evidence"]:
            source = files[row["file"]].decode().splitlines()
            assert row["fields"] == dict(zip(source[0].split(","), source[row["row"]-1].split(",")))
    s = report["summary"]
    assert s["overcharges"] == "5.00" and s["unpaid_exposure_pending_review"] == "170.00"
    assert s["ledger_total"] == s["bank_total"] == truth["bank_total"]
    assert {p: v["ledger"] for p, v in s["payouts"].items()} == truth["payouts"]
    assert all(p["status"] == "BALANCED" for p in s["payouts"].values())
    assert s["payouts"]["SYNTHETIC-P1"]["transactions"] == ["B1", "B2"]
    assert s["counts"][LEDGER] == dict(loaded=35, used=34, duplicate_export=1, quarantined=0)
    assert s["issues"][0]["id"] == "E18"
    items = report["items"]
    for item, triple in truth["items"].items():
        if item not in ("G03", "G06"):  # no return entitlement calculation in this scope
            assert [items[item][key] for key in ("expected", "actual", "delta")] == triple
    assert items["G09"]["status"] == "UNKNOWN_EXPECTED"
    assert items["G10"]["status"] == "OVERPAYMENT"
    assert items["G05"]["status"] == "PENDING_COVERAGE"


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
    assert result.summary["overcharges"] == (Decimal("1.01") if status == "UNDERPAYMENT" else 0)


@pytest.mark.parametrize("proceeds,commission", [("200.04", "20.00"), ("200.05", "20.01"), ("200.06", "20.01")])
def test_rounding(files, proceeds, commission):
    files[ORDERS] = files[ORDERS].replace(b"200.00", proceeds.encode(), 1)
    assert run(files).items["G01"]["expected"] == Decimal(proceeds) - Decimal(commission) - 10


def test_separate_shipping(files):
    files[LEDGER] = files[LEDGER].replace(b"-10.00", b"-11.01", 1)
    result = run(files)
    assert list(result.findings.component) == ["SALE", "COMMISSION_FEE", "SHIPPING_FEE"]
    assert result.findings.finding_id.is_unique
    assert result.summary["overcharges"] == Decimal("6.01")
    assert result.summary["shipping_overcharges"] == Decimal("1.01")


def test_ambiguous_rate(files):
    files[CARD] += files[CARD].splitlines()[1] + b"\n"
    result = run(files)
    assert result.findings.empty
    assert result.items["G01"]["status"] == "UNKNOWN_EXPECTED"


def test_conflict(files):
    files[LEDGER] += files[LEDGER].splitlines()[1].replace(b"200.00", b"201.00") + b"\n"
    result = run(files)
    assert result.summary["counts"][LEDGER] == dict(loaded=36, used=33, duplicate_export=1, quarantined=2)
    assert len([x for x in result.summary["issues"] if x["id"] == "E01"]) == 2
    assert result.items["G02"]["status"] == "INSUFFICIENT"
    assert list(result.findings.order_item_id) == ["G01"]


@pytest.mark.parametrize("file,old,bad", [
    (LEDGER, b"200.00", b"NaN"), (ORDERS, b"INR", b"USD"), (BANK, b"300.00", b"=3*100"),
    (ORDERS, b"2026-08-03", b"2026-02-30"), (LEDGER, b"200.00", b"1e10"),
])
def test_quarantine(files, file, old, bad):
    files[file] = files[file].replace(old, bad, 1)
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
    assert list(result.findings.order_item_id) == ["G02"]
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
    assert result.findings.empty
