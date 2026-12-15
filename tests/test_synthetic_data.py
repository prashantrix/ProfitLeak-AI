"""SYNTHETIC SynthMart India fixture acceptance checks. No application engine."""
import ast
import csv
import hashlib
import json
import subprocess
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

import pytest

from scripts.generate_synthetic_data import generate
from scripts.verify_synthetic_data import verify

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "datasets/synthetic"
GOLD = ROOT / "tests/fixtures/golden"


def hashes(path):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in path.iterdir()}


def rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check_set(path, orders, counts):
    manifest = json.loads((path / "manifest.json").read_text())
    truth = json.loads((path / "ground_truth.json").read_text())
    assert manifest["RULES_VERSION"] == "synthetic-1"
    assert manifest["amount_tolerance"] == "1.00"
    assert manifest["seed"] == (20261216 if orders == 600 else 20261215)
    if orders == 600:
        assert "do not tune the engine against this set" in manifest["notice"]
    digests = hashes(path)
    assert len(digests) == 6
    del digests["manifest.json"]
    assert manifest["sha256"] == digests
    for p in path.iterdir():
        assert b"SYNTHETIC" in p.read_bytes()
    items = rows(path / "orders.csv")
    assert len({r["order_id"] for r in items}) == orders
    assert len(items) == orders * 14 // 10
    assert manifest["row_counts"] == {p.name: len(rows(p)) for p in path.glob("*.csv")}
    assert manifest["anomaly_counts"] == Counter(a["rule_id"] for a in truth["anomalies"]) == dict(
        zip(("REC-001", "REC-002", "REC-006"), counts)
    )
    assert manifest["control_counts"] == Counter(c["type"] for c in truth["controls"]) == {
        "pending": 10, "outside_coverage": 10, "two_returns": 6, "export_repeat": 5,
        "within_tolerance": 8, "unknown_category": 3, "overpayment": 5,
        "split_credit": 1, "delayed_credit": 1,
    }
    verify(path)


@pytest.mark.parametrize("name,n,counts", [
    ("demo", 1000, (12, 15, 8)), ("heldout", 600, (7, 9, 4)),
])
def test_published_and_reproducible(tmp_path, name, n, counts):
    for target in (tmp_path / "a", tmp_path / "b"):
        generate(target, name)
        assert hashes(target) == hashes(DATA / name)
    check_set(DATA / name, n, counts)


def test_seed(tmp_path):
    generate(tmp_path, "demo", seed=777)
    assert hashes(tmp_path)["orders.csv"] != hashes(DATA / "demo")["orders.csv"]
    verify(tmp_path)


def test_scale(tmp_path):
    for sub in ("first", "repeat"):
        subprocess.run([sys.executable, str(ROOT / "scripts/generate_synthetic_data.py"),
                        "--orders", "10000", "--output", str(tmp_path / sub)], check=True)
    assert hashes(tmp_path / "first") == hashes(tmp_path / "repeat")
    check_set(tmp_path / "first", 10000, (12, 15, 8))


@pytest.mark.parametrize("path", [GOLD, DATA / "demo", DATA / "heldout"])
def test_payouts_and_amounts(path):
    ledger, bank = defaultdict(Decimal), defaultdict(Decimal)
    seen = {}
    for r in rows(path / "settlements.csv"):
        if r["entry_id"] in seen:
            assert seen[r["entry_id"]] == r
            continue
        seen[r["entry_id"]] = r
        ledger[r["payout_id"]] += Decimal(r["amount"])
    for r in rows(path / "bank_transactions.csv"):
        bank[r["reference"]] += Decimal(r["amount"])
    assert ledger == bank
    for p in path.glob("*.csv"):
        for row in rows(p):
            for field in ("amount", "item_proceeds", "shipping_fee", "commission_percent"):
                if field in row:
                    assert Decimal(row[field]).as_tuple().exponent == -2


def test_no_float():
    for name in ("generate", "verify"):
        tree = ast.parse((ROOT / f"scripts/{name}_synthetic_data.py").read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            assert not (isinstance(node, ast.Constant) and isinstance(node.value, float))
            assert not (isinstance(node, ast.Name) and node.id == "float")


def test_golden():
    verify(GOLD)
    expected = json.loads((GOLD / "expected.json").read_text())
    assert len(rows(GOLD / "orders.csv")) == len(expected["items"]) == 12
    assert Counter(x["rule_id"] for x in expected["anomalies"]) == {
        "REC-001": 1, "REC-002": 1, "REC-006": 1}
    md = (GOLD / "golden.md").read_text(encoding="utf-8")
    for key, values in expected["items"].items():
        assert "| " + " | ".join([key, *(x or "null" for x in values)]) + " |" in md
    for p in GOLD.iterdir():
        assert b"SYNTHETIC" in p.read_bytes()


@pytest.mark.parametrize("target", ["anomalies", "controls"])
def test_corrupt_truth_even_after_rehash(tmp_path, target):
    generate(tmp_path, "demo")
    p = tmp_path / "ground_truth.json"
    truth = json.loads(p.read_text())
    if target == "anomalies":
        truth[target][0]["delta"] = "999.99"
    else:
        truth[target][0]["type"] = "pending" if truth[target][0]["type"] != "pending" else "overpayment"
    p.write_text(json.dumps(truth))
    m = tmp_path / "manifest.json"
    manifest = json.loads(m.read_text())
    manifest["sha256"][p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
    m.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="labels"):
        verify(tmp_path)


@pytest.mark.parametrize("filename,old,new,problem", [
    ("bank_transactions.csv", "300.00", "300.01", "signed payout sums"),
    ("fee_rate_card.csv", "10.00,10.00", "11.00,10.00", "labels"),
    ("settlements.csv", "E09,", "E08,", "signed payout sums"),
    ("orders.csv", "2026-08-03", "2026-10-31", "deadline not covered"),
])
def test_verifier_rejects_changed_inputs(tmp_path, filename, old, new, problem):
    for p in GOLD.iterdir():
        (tmp_path / p.name).write_bytes(p.read_bytes())
    path = tmp_path / filename
    path.write_bytes(path.read_bytes().replace(old.encode(), new.encode(), 1))
    with pytest.raises(ValueError, match=problem):
        verify(tmp_path)


def test_replayed_debit_is_not_a_second_charge(tmp_path):
    # SYNTHETIC: rebalance the bank so only the stale REC-006 label can fail.
    for p in GOLD.iterdir():
        data = p.read_bytes()
        if p.name == "settlements.csv":
            data = data.replace(b"E09,", b"E08,")
        if p.name == "bank_transactions.csv":
            data = data.replace(b"325.00", b"345.00")
        (tmp_path / p.name).write_bytes(data)
    with pytest.raises(ValueError, match="anomaly labels"):
        verify(tmp_path)
