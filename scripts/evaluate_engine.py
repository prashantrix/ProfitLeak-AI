"""Run one named synthetic profile. Only the scorer reads the answer file."""
import argparse
import json
import subprocess
import sys
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from engine import reconcile
from engine.inputs import COLUMNS

RULES = ("REC-001", "REC-002", "REC-006")


def identity(row):
    return (row["order_item_id"], row.get("return_id") or "")


def ratio(n, d):
    return f"{n}/{d} ({Decimal(n) * 100 / d:.2f}%)" if d else "0/0 (undefined)"


def score(result, truth):
    summary = result.summary
    findings = result.findings.to_dict("records")
    lines = ["rule TP FP FN precision=TP/(TP+FP) recall=TP/(TP+FN)"]
    failures = []
    for rule in RULES:
        expected = {identity(a): a for a in truth["anomalies"] if a["rule_id"] == rule}
        seen = set()
        tp = fp = 0
        for row in findings:
            if row["rule_id"] != rule:
                continue
            item = identity(row)
            if item not in expected or item in seen or row["component"] == "SHIPPING_FEE":
                fp += 1
                failures.append(f"unexpected {row['finding_id']}")
                continue
            seen.add(item)
            tp += 1
            label = expected[item]
            for field, target in [("expected", "expected_amount"), ("actual", "actual_amount"),
                                  ("delta", "delta"), ("RULES_VERSION", "rule_version")]:
                value = row[field]
                if (str(value) if value is not None else None) != label[target]:
                    failures.append(f"{rule} {item} {field} {value} vs {label[target]}")
        missed = sorted(expected.keys() - seen)
        failures.extend(f"missed {rule} {item}" + (f" return {rid}" if rid else "")
                        for item, rid in missed)
        lines.append(f"{rule} {tp} {fp} {len(missed)} {ratio(tp, tp+fp)} {ratio(tp, tp+len(missed))}")
    hits = {r["order_item_id"] for r in findings}
    controls = truth["controls"]
    item_controls = [c["order_item_id"] for c in controls if "order_item_id" in c]
    bank_controls = [c["payout_id"] for c in controls if "payout_id" in c]
    flagged = hits.intersection(item_controls)
    unbalanced = [p for p in bank_controls if summary["payouts"][p]["status"] != "BALANCED"]
    failures.extend(f"control {key}" for key in sorted(flagged) + unbalanced)
    lines.append(f"controls flagged {len(flagged)}/{len(item_controls)} items, "
                 f"unbalanced {len(unbalanced)}/{len(bank_controls)} bank controls")
    for kind in ("two_returns", "export_repeat"):
        subset = [c for c in controls if c["type"] == kind]
        lines.append(f"{kind} hits {sum(c['order_item_id'] in hits for c in subset)}/{len(subset)}")
    lines.append(f"overlap items {summary['overlap_items']} unverified returns "
                 f"{summary['unverified_return_count']} debits {summary['unverified_debit_count']}")
    if summary["unverified_return_count"]:
        failures.append("unverified return deductions in labelled fixture")
    for rule, amount in summary["overcharges_by_rule"].items():
        control = sum((Decimal(a["delta"]) for a in truth["anomalies"] if a["rule_id"] == rule),
                      Decimal("0.00"))
        lines.append(f"{rule} INR {amount}")
        if amount != control:
            failures.append(f"{rule} total {amount} vs {control}")
    exposure = sum(Decimal(a["expected_amount"]) for a in truth["anomalies"] if a["rule_id"] == "REC-001")
    if exposure != summary["unpaid_exposure_pending_review"]:
        failures.append(f"unpaid exposure differs from {exposure}")
    shipping = [r["finding_id"] for r in findings if r["component"] == "SHIPPING_FEE"]
    lines.append(f"shipping findings {len(shipping)} {shipping}")
    for name, c in summary["counts"].items():
        if c["loaded"] != c["used"] + c["duplicate_export"] + c["quarantined"] or c["quarantined"]:
            failures.append(f"invalid counts {name} {c}")
        lines.append(f"{name} {c}")
    payouts = summary["payouts"]
    if (any(v["status"] != "BALANCED" for v in payouts.values()) or summary["unmatched_entry_ids"]
            or summary["ledger_total"] != summary["bank_total"]):
        failures.append("unbalanced or unmatched movements")
    lines.append(f"payouts {len(payouts)} ledger {summary['ledger_total']} bank {summary['bank_total']}")
    lines.append(f"statuses {summary['by_status']}")
    lines.append(f"INR overcharges {summary['overcharges']} including shipping "
                 f"{summary['shipping_overcharges']}, unpaid exposure pending review "
                 f"{summary['unpaid_exposure_pending_review']}")
    return lines, failures


def evaluate(path):
    manifest = json.loads((path / "manifest.json").read_bytes())
    files = {name: (path / name).read_bytes() for name in COLUMNS}
    start = perf_counter_ns()
    result = reconcile(files, manifest)
    elapsed = perf_counter_ns() - start
    labels = (path / "ground_truth.json").read_bytes()
    lines, failures = score(result, json.loads(labels))
    for name, data in (files | {"ground_truth.json": labels}).items():
        if sha256(data).hexdigest() != manifest["sha256"][name]:
            failures.append(f"hash mismatch {name}")
    lines.append(f"orders {manifest['order_count']} engine_ms {Decimal(elapsed)/1000000} "
                 f"run {result.summary['context']['run_id']}")
    return lines, failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=["demo", "heldout2", "scale"])
    parser.add_argument("--output", type=Path, help="Also write the table to a new text file")
    args = parser.parse_args()
    if args.profile == "scale":
        with TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, "scripts/generate_synthetic_data.py",
                            "--orders", "10000", "--output", tmp], check=True)
            lines, failures = evaluate(Path(tmp))
    else:
        lines, failures = evaluate(Path("datasets/synthetic") / args.profile)
    report = "\n".join([args.profile, *lines, *failures])
    print(report)
    if args.output:
        with args.output.open("x", encoding="utf-8") as out:
            print(report, file=out)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
