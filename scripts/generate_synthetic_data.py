"""SYNTHETIC SynthMart India generator. Never reads or writes the golden fixture."""
import argparse
import csv
import hashlib
import json
import random
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

RULES_VERSION = "synthetic-1"
NOTICE = "SYNTHETIC SynthMart India | fictional INR data only"
CENT = Decimal("0.01")
RETURN_FEE = Decimal("20.00")
START = date(2026, 8, 1)
END = date(2026, 11, 1)
ROOT = Path(__file__).resolve().parents[1] / "datasets/synthetic"
PROFILES = {"demo": (20261215, 1000, (12, 15, 8)), "heldout": (20261216, 600, (7, 9, 4))}
RATES = [
    ("SYNTHETIC-Home", "2026-01-01", "2026-09-01", "10.00", "25.00"),
    ("SYNTHETIC-Home", "2026-09-01", "2027-01-01", "12.00", "25.00"),
    ("SYNTHETIC-Books", "2026-01-01", "2027-01-01", "7.50", "15.00"),
]


def money(value):
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def write_json(path, obj):
    path.write_bytes((json.dumps(obj, indent=2, sort_keys=True) + "\n").encode())


def generate(output, name="demo", seed=None, orders=None):
    default_seed, size, errors = PROFILES[name]
    seed = default_seed if seed is None else seed
    size = size if orders is None else orders
    if size < 100:
        raise ValueError("SYNTHETIC profiles require at least 100 orders")
    rng = random.Random(seed)
    output = Path(output)
    if output.resolve() == Path(__file__).resolve().parents[1] / "tests/fixtures/golden":
        raise ValueError("SYNTHETIC golden is hand-written")
    output.mkdir(parents=True, exist_ok=True)
    labels, controls, items, ledger, bank = [], [], [], [], []
    payouts = defaultdict(lambda: Decimal("0.00"))
    cases = dict(zip(("REC-001", "REC-002", "REC-006"), errors))
    cases.update(pending=10, outside_coverage=10, two_returns=6, export_repeat=5,
                 within_tolerance=8, unknown_category=3, overpayment=5)
    count = size * 14 // 10
    plan = [case for case, n in cases.items() for _ in range(n)]
    plan += ["normal"] * (count - len(plan))
    rng.shuffle(plan)
    order_numbers = list(range(1, size + 1)) + rng.sample(range(1, size + 1), count - size)
    placed = {n: START + timedelta(days=rng.randrange(63)) for n in range(1, size + 1)}
    entry_no = 0

    for number, (order, case) in enumerate(zip(order_numbers, plan), 1):
        item = f"I{number:06d}"
        gross = money(Decimal(str(rng.randint(25000, 450000))) * CENT)
        delivery = placed[order] + timedelta(days=rng.randint(1, 5))
        if case == "outside_coverage":
            delivery = END + timedelta(days=rng.randint(1, 20))
        status = {"pending": "PENDING", "REC-006": "RETURNED_PARTIAL",
                  "two_returns": "RETURNED_PARTIAL"}.get(case, "DELIVERED")
        category = rng.choice(("SYNTHETIC-Home", "SYNTHETIC-Books"))
        if case == "unknown_category":
            category = "SYNTHETIC-Unlisted"
        items.append((f"O{order:06d}", item, placed[order], "" if status == "PENDING" else delivery,
                      status, category, gross, "INR"))
        if case in ("pending", "outside_coverage"):
            reason = "Delivery pending." if case == "pending" else "Delivery after statement coverage."
            controls.append(dict(type=case, order_item_id=item, reason=reason))
            continue

        # Unknown-category postings are observations only, never an independent expectation.
        if case == "unknown_category":
            commission, shipping = Decimal("30.00"), Decimal("15.00")
        else:
            rate, ship = next(r[3:] for r in RATES if r[0] == category and
                              r[1] <= delivery.isoformat() < r[2])
            commission = money(gross * Decimal(rate) / Decimal("100"))
            shipping = Decimal(ship)
        normal_net = None if case == "unknown_category" else gross - commission - shipping
        identity = dict(order_item_id=item, rule_version=RULES_VERSION)
        if case == "REC-001":
            labels.append(dict(identity, rule_id=case, expected_amount=str(normal_net),
                               actual_amount=None, delta=None, reason="No SALE after the covered deadline."))
            continue

        # Weekly payouts, 7 to 13 calendar days after delivery.
        day = delivery + timedelta(days=7 + (6 - delivery.weekday()))
        payout = "SYNTHETIC-P" + day.strftime("%Y%m%d")
        charged = commission
        if case == "REC-002":
            extra = money(Decimal(str(rng.randint(101, 2500))) * CENT)
            charged += extra
            labels.append(dict(identity, rule_id=case, expected_amount=str(normal_net),
                               actual_amount=str(normal_net - extra), delta=str(extra),
                               reason="Commission exceeds card by more than INR 1.00."))
        elif case == "within_tolerance":
            charged += rng.choice([Decimal("0.50"), Decimal("1.00")])
            controls.append(dict(type=case, order_item_id=item, reason="Excess at or below tolerance."))
        elif case == "overpayment":
            charged -= Decimal("3.00")
            controls.append(dict(type=case, order_item_id=item, expected_amount=str(normal_net),
                                 actual_amount=str(normal_net + Decimal("3.00")), delta="-3.00",
                                 reason="Above expected net. Exclude from losses."))
        elif case == "unknown_category":
            controls.append(dict(type=case, order_item_id=item, expected_amount=None,
                                 reason="Missing independent category rate."))

        parts = [("SALE", gross, ""), ("COMMISSION_FEE", -charged, ""), ("SHIPPING_FEE", -shipping, "")]
        if case in ("REC-006", "two_returns"):
            rid = f"R{number:06d}A"
            refund = Decimal("50.00")
            parts.extend([("REFUND", -refund, rid), ("RETURN_DEDUCTION", -RETURN_FEE, rid)])
            if case == "REC-006":
                parts.append(("RETURN_DEDUCTION", -RETURN_FEE, rid))
                allowed_net = normal_net - refund - RETURN_FEE
                labels.append(dict(identity, rule_id=case, return_id=rid,
                                   expected_amount=str(allowed_net), actual_amount=str(allowed_net - RETURN_FEE),
                                   delta=str(RETURN_FEE), reason="Second distinct debit on one verified return."))
            else:
                second = f"R{number:06d}B"
                parts.extend([("REFUND", -refund, second), ("RETURN_DEDUCTION", -RETURN_FEE, second)])
                controls.append(dict(type=case, order_item_id=item, return_ids=[rid, second],
                                     reason="Two independently referenced partial refunds."))
        for kind, amount, rid in parts:
            entry_no += 1
            eid = f"E{entry_no:07d}"
            row = (eid, payout, day, item, kind, amount, "INR", rid)
            ledger.append(row)
            payouts[day] += amount
            if case == "export_repeat" and kind == "COMMISSION_FEE":
                ledger.append(row)
                controls.append(dict(type=case, order_item_id=item, entry_id=eid,
                                     reason="Identical export copy of the same posting."))

    for index, day in enumerate(sorted(payouts)):
        payout = "SYNTHETIC-P" + day.strftime("%Y%m%d")
        total = payouts[day]
        credits = [total]
        if index == 0:
            first = money(total / Decimal("2"))
            credits = [first, total - first]
            controls.append(dict(type="split_credit", payout_id=payout, reason="Two credits settle one payout."))
        if index == 1:
            controls.append(dict(type="delayed_credit", payout_id=payout, reason="Credit posted five days later."))
        for value in credits:
            bank.append((f"B{len(bank)+1:04d}", day + timedelta(days=5 if index == 1 else 1),
                         value, "INR", payout, NOTICE))

    counts = {}
    def save(filename, header, records):
        with (output / filename).open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(header.split())
            writer.writerows(records)
        counts[filename] = len(records)

    save("orders.csv", "order_id order_item_id order_date delivery_date status category item_proceeds currency", items)
    save("settlements.csv", "entry_id payout_id settlement_date order_item_id entry_type amount currency return_id", ledger)
    save("bank_transactions.csv", "txn_id txn_date amount currency reference narration", bank)
    save("fee_rate_card.csv", "category effective_from effective_to commission_percent shipping_fee", RATES)
    write_json(output / "ground_truth.json", dict(notice=NOTICE, anomalies=labels, controls=controls))
    hashes = {p: hashlib.sha256((output / p).read_bytes()).hexdigest() for p in [*counts, "ground_truth.json"]}
    write_json(output / "manifest.json", dict(
        notice=NOTICE + (" | do not tune the engine against this set" if name == "heldout" else ""),
        dataset=name, seed=seed, generator_version="1.0", RULES_VERSION=RULES_VERSION,
        coverage_start=str(START), coverage_end=str(END), as_of="2026-12-15",
        settlement_rule="INR dates in India. Eligible delivery + 7 days, due within 7 further days. "
                        "Strictly past day 14 and covered [start,end). One INR 20 debit per refund ID.",
        pricing="Delivery date selects [from,to) rate. Commission rounded half up to paise per item.",
        amount_tolerance="1.00", return_allowance=str(RETURN_FEE), row_counts=counts,
        order_count=size, sha256=hashes, anomaly_counts=Counter(x["rule_id"] for x in labels),
        control_counts=Counter(x["type"] for x in controls)))
    print(f"SYNTHETIC {name}: {size} orders, {count} items, {len(labels)} planted cases")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=NOTICE)
    parser.add_argument("--set", choices=PROFILES, default="demo")
    parser.add_argument("--orders", type=int)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--output", type=Path, help="Set directory. Custom runs default to a separate directory.")
    args = parser.parse_args()
    custom = args.orders is not None or args.seed is not None
    generate(args.output or ROOT / ("custom" if custom else args.set), args.set, args.seed, args.orders)
