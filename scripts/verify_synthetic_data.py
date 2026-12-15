"""SYNTHETIC fixture checker for SynthMart India synthetic-1 only. No generator imports."""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HEADERS = {
    "orders.csv": "order_id order_item_id order_date delivery_date status category item_proceeds currency",
    "settlements.csv": "entry_id payout_id settlement_date order_item_id entry_type amount currency return_id",
    "bank_transactions.csv": "txn_id txn_date amount currency reference narration",
    "fee_rate_card.csv": "category effective_from effective_to commission_percent shipping_fee",
}
ZERO = Decimal("0.00")
LIMIT = Decimal("1.00")
ALLOWANCE = Decimal("20.00")


def require(condition, message):
    if not condition:
        raise ValueError("SYNTHETIC validation failed: " + message)


def amount(text):
    require(re.fullmatch(r"-?\d+\.\d{2}", text), f"invalid money {text!r}")
    return Decimal(text)


def read_csv(folder, filename):
    with (folder / filename).open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == HEADERS[filename].split(), filename)
        rows = list(reader)
    require(rows and any("SYNTHETIC" in str(row) for row in rows), filename)
    for row in rows:
        require(None not in row and None not in row.values(), "column count")
        require(row.get("currency", "INR") == "INR", "currency")
    return rows


def compare_labels(actual, records, name):
    # Label prose is explanatory. All machine-readable fields must agree exactly.
    observed = []
    for row in records:
        reason = row.get("reason", "")
        require(reason.strip() and len(reason.splitlines()) == 1, name + " reason")
        observed.append({k: v for k, v in row.items() if k != "reason"})
    canonical = lambda rows: Counter(json.dumps(r, sort_keys=True) for r in rows)
    require(canonical(actual) == canonical(observed), name + " labels")


def check_bank(rows, totals, days, controls):
    credits = defaultdict(Decimal)
    refs = Counter()
    ids = set()
    for row in rows:
        p = row["reference"]
        value = amount(row["amount"])
        require(p in totals and value > ZERO and row["txn_id"] not in ids, "bank reference")
        ids.add(row["txn_id"])
        lag = (date.fromisoformat(row["txn_date"]) - days[p]).days
        require(lag in (1, 5), "posting lag")
        if lag == 5:
            controls.append(dict(type="delayed_credit", payout_id=p))
        refs[p] += 1
        credits[p] += value
    require(credits == totals, "signed payout sums")
    for p, n in refs.items():
        require(n in (1, 2), "credit count")
        if n == 2:
            controls.append(dict(type="split_credit", payout_id=p))


def inspect_items(inputs, meta):
    start, end, cutoff = (date.fromisoformat(meta[k]) for k in ("coverage_start", "coverage_end", "as_of"))
    rates = inputs["fee_rate_card.csv"]
    entries, days, results = {}, {}, {}
    ledger = defaultdict(list)
    totals = defaultdict(Decimal)
    controls, anomalies = [], []
    for row in inputs["settlements.csv"]:
        key, item, payout = row["entry_id"], row["order_item_id"], row["payout_id"]
        require(key and payout and item, "missing posting identity")
        if key in entries:
            require(row == entries[key], "conflicting repeated entry")
            controls.append(dict(type="export_repeat", order_item_id=item, entry_id=key))
            continue
        entries[key] = row
        day = date.fromisoformat(row["settlement_date"])
        require(start <= day < end and days.setdefault(payout, day) == day, "payout date")
        value = amount(row["amount"])
        kind = row["entry_type"]
        require(kind in {"SALE", "COMMISSION_FEE", "SHIPPING_FEE", "REFUND", "RETURN_DEDUCTION"}, kind)
        require(value != ZERO and (value > ZERO) == (kind == "SALE"), "posting sign")
        require(bool(row["return_id"]) == (kind in ("REFUND", "RETURN_DEDUCTION")), "return reference")
        ledger[item].append(row)
        totals[payout] += value

    for order in inputs["orders.csv"]:
        item = order["order_item_id"]
        require(item and order["order_id"] and item not in results, "item identity")
        status = order["status"]
        gross = amount(order["item_proceeds"])
        postings = ledger.pop(item, [])
        results[item] = [None, None, None]
        if status == "PENDING":
            require(not postings and not order["delivery_date"], item)
            controls.append(dict(type="pending", order_item_id=item))
            continue
        require(status in ("DELIVERED", "RETURNED_PARTIAL"), "unexpected fixture status")
        delivered = date.fromisoformat(order["delivery_date"])
        require(date.fromisoformat(order["order_date"]) <= delivered <= cutoff, "order dates")
        valid = [r for r in rates if r["category"] == order["category"]
                 and date.fromisoformat(r["effective_from"]) <= delivered < date.fromisoformat(r["effective_to"])]
        require(len(valid) <= 1, "overlapping rates")
        expected = None
        if valid:
            rate = valid[0]
            fee = (gross * amount(rate["commission_percent"]) / Decimal("100")).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP)
            shipping = amount(rate["shipping_fee"])
            expected = gross - fee - shipping
            results[item][0] = str(expected)
        key = dict(order_item_id=item, rule_version="synthetic-1")
        if not postings:
            require((cutoff - delivered).days > 14 and status == "DELIVERED", "not past window")
            if delivered >= end:
                require(delivered > end, "outside control must be after coverage")
                controls.append(dict(type="outside_coverage", order_item_id=item))
            else:
                require(start <= delivered and (end - delivered).days > 14, "deadline not covered")
                anomalies.append(dict(key, rule_id="REC-001", expected_amount=str(expected),
                                      actual_amount=None, delta=None))
            continue

        sums = defaultdict(Decimal)
        refunds, deductions = {}, defaultdict(list)
        for r in postings:
            age = (days[r["payout_id"]] - delivered).days
            require(7 <= age <= 14, "settlement window")
            kind, rid, value = r["entry_type"], r["return_id"], amount(r["amount"])
            sums[kind] += value
            if kind == "REFUND":
                require(rid not in refunds, "ambiguous refund")
                refunds[rid] = value
            if kind == "RETURN_DEDUCTION":
                deductions[rid].append(-value)
        require(sums["SALE"] == gross and sums["COMMISSION_FEE"] < ZERO and sums["SHIPPING_FEE"] < ZERO, item)
        require(refunds.keys() == deductions.keys() and bool(refunds) == (status == "RETURNED_PARTIAL"), item)
        actual = sum(sums.values(), ZERO)
        results[item][1] = str(actual)
        if not valid:
            controls.append(dict(type="unknown_category", order_item_id=item, expected_amount=None))
            continue
        require(sums["SHIPPING_FEE"] == -shipping, "shipping")
        expected += sum(refunds.values(), ZERO) - ALLOWANCE * len(refunds)
        delta = expected - actual
        amounts = dict(expected_amount=str(expected), actual_amount=str(actual), delta=str(delta))
        results[item] = [str(expected), str(actual), str(delta)]
        excess = -sums["COMMISSION_FEE"] - fee
        if excess > LIMIT:
            anomalies.append(dict(key, rule_id="REC-002", **amounts))
        elif excess > ZERO:
            controls.append(dict(type="within_tolerance", order_item_id=item))
        elif delta < ZERO:
            controls.append(dict(type="overpayment", order_item_id=item, **amounts))
        if len(refunds) == 2:
            controls.append(dict(type="two_returns", order_item_id=item, return_ids=sorted(refunds)))
        for rid, charges in deductions.items():
            require(all(v == ALLOWANCE for v in charges), "unsupported deduction")
            if len(charges) > 1 and sum(charges, ZERO) > ALLOWANCE:
                anomalies.append(dict(key, rule_id="REC-006", return_id=rid, **amounts))

    require(not ledger, "unlinked posting")
    flagged = {a["order_item_id"] for a in anomalies}
    require(not any(c.get("order_item_id") in flagged for c in controls), "flagged control")
    check_bank(inputs["bank_transactions.csv"], totals, days, controls)
    return anomalies, controls, results, totals


def verify(folder):
    folder = Path(folder)
    golden = (folder / "expected.json").exists()
    meta = json.loads((folder / ("expected.json" if golden else "manifest.json")).read_bytes())
    require(meta["RULES_VERSION"] == "synthetic-1" and meta["amount_tolerance"] == "1.00"
            and meta["return_allowance"] == "20.00" and "SYNTHETIC" in meta["notice"], "parameters")
    inputs = {file: read_csv(folder, file) for file in HEADERS}
    findings, controls, items, totals = inspect_items(inputs, meta)
    truth = meta if golden else json.loads((folder / "ground_truth.json").read_bytes())
    compare_labels(findings, truth["anomalies"], "anomaly")
    compare_labels(controls, truth["controls"], "control")
    if golden:
        require(items == truth["items"], "hand calculations")
        require({k: str(v) for k, v in totals.items()} == truth["payouts"], "golden payouts")
        require(sum(totals.values(), ZERO) == amount(truth["bank_total"]), "bank total")
        known = sum((amount(a["delta"]) for a in findings if a["delta"] is not None), ZERO)
        require(known == amount(truth["known_positive_anomaly_delta"]), "known impact")
    else:
        require(meta["row_counts"] == {k: len(v) for k, v in inputs.items()}, "row counts")
        require(meta["order_count"] == len({r["order_id"] for r in inputs["orders.csv"]}), "orders")
        require(meta["anomaly_counts"] == Counter(x["rule_id"] for x in findings), "cases")
        require(meta["control_counts"] == Counter(x["type"] for x in controls), "controls")
        hashes = {f: hashlib.sha256((folder / f).read_bytes()).hexdigest()
                  for f in [*HEADERS, "ground_truth.json"]}
        require(hashes == meta["sha256"], "SHA-256")
    print(f"SYNTHETIC {folder.name}: verified {len(items)} items, {len(findings)} anomalies, "
          f"{len(controls)} controls, {len(totals)} balanced payouts")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folders", nargs="*", type=Path)
    root = Path(__file__).resolve().parents[1]
    args = parser.parse_args()
    for directory in args.folders or [root / "datasets/synthetic/demo", root / "datasets/synthetic/heldout",
                                      root / "tests/fixtures/golden"]:
        verify(directory)
