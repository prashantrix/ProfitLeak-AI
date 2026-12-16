"""Money stays Decimal until explicit JSON serialization."""
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP, localcontext
from hashlib import sha256

import pandas as pd

from .inputs import BANK, CARD, COLUMNS, LEDGER, ORDERS, day, load, money
from .returns import check_returns

RULES_VERSION = "synthetic-1"
ZERO = Decimal("0.00")
WEEK = timedelta(days=7)
FEES = {"COMMISSION_FEE": "Commission", "SHIPPING_FEE": "Shipping"}
COLUMNS_OUT = """
finding_id rule_id RULES_VERSION order_item_id component expected actual delta expected_net
expected_fee actual_fee classification evidence_state evidence coverage absence_query
reason impact_group run_id review_note return_id
""".split()


@dataclass
class Run:
    findings: pd.DataFrame
    summary: dict
    items: dict

    def to_json(self):
        rows = self.findings.to_dict("records")
        # Compact interchange format shared with the hand-calculated fixture.
        anomalies = [
            dict(rule_id=f["rule_id"], rule_version=f["RULES_VERSION"],
                 order_item_id=f["order_item_id"], expected_amount=f["expected"],
                 actual_amount=f["actual"], delta=f["delta"], reason=f["reason"],
                 **({"return_id": f["return_id"]} if f["rule_id"] == "REC-006" else {}))
            for f in rows
        ]
        return json.dumps(dict(summary=self.summary, findings=rows, items=self.items,
                               anomalies=anomalies), sort_keys=True, default=str, allow_nan=False)


def group(rows, key):
    groups = defaultdict(list)
    for row in rows:
        groups[row["fields"][key]].append(row)
    return groups


def total(rows):
    return sum((money(r["fields"]["amount"]) for r in rows), ZERO)


def payout_controls(ledger, bank, summary):
    postings, credits = group(ledger, "payout_id"), group(bank, "reference")
    payouts = {}
    for ref in sorted(postings.keys() | credits.keys()):
        entries, txns = postings[ref], credits[ref]
        posted = total(entries) if entries else None
        received = total(txns) if txns else None
        status = "UNMATCHED"
        if entries and txns:
            status = "BALANCED" if posted == received else "DIFFERENCE"
        payouts[ref] = dict(ledger=posted, bank=received, status=status,
                            transactions=[r["fields"]["txn_id"] for r in txns])
    summary.update(ledger_total=total(ledger), bank_total=total(bank), payouts=payouts)


def price(order, rates, delivered):
    applicable = [r for r in rates if day(r["fields"]["effective_from"]) <= delivered
                  < day(r["fields"]["effective_to"])]
    if len(applicable) != 1:
        return None, {}, None
    card = applicable[0]["fields"]
    gross = money(order["item_proceeds"])
    commission = (gross * money(card["commission_percent"]) / 100).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    shipping = money(card["shipping_fee"])
    return applicable[0], {"COMMISSION_FEE": commission, "SHIPPING_FEE": shipping}, gross - commission - shipping


def check_item(source, rows, rates, context, blocked, findings):
    order = source["fields"]
    key = order["order_item_id"]
    item = dict(expected=None, actual=None, delta=None, status="INSUFFICIENT",
                entries=[r["fields"]["entry_id"] for r in rows])
    if order["status"] in ("PENDING", "CANCELLED"):
        item["status"] = order["status"]
        return item
    delivered = day(order["delivery_date"])
    eligible = delivered + WEEK
    deadline = eligible + WEEK
    start, end, cutoff = (day(context[k]) for k in ("coverage_start", "coverage_end", "as_of"))
    card, scheduled, net = price(order, rates, delivered)
    item.update(eligible=cutoff >= eligible, eligibility_date=eligible, deadline=deadline,
                expected=net)
    coverage = [context["coverage_start"], context["coverage_end"]]
    by_type = group(rows, "entry_type")
    if blocked or any(not start <= day(r["fields"]["settlement_date"]) < end or
                      day(r["fields"]["settlement_date"]) > cutoff for r in rows):
        return item
    base = dict(RULES_VERSION=RULES_VERSION, order_item_id=key, impact_group=key,
                run_id=context["run_id"], coverage=coverage, expected_net=net,
                evidence=[source, card, *rows], evidence_state="SUPPORTED")
    if not by_type["SALE"]:
        if order["status"] != "DELIVERED":
            item["status"] = "RETURN_OUT_OF_SCOPE"
        elif delivered < start or deadline >= end:
            item["status"] = "PENDING_COVERAGE"
        elif cutoff <= deadline:
            item["status"] = "NOT_DUE"
        elif not card:
            item["status"] = "UNKNOWN_EXPECTED"
        elif rows:
            item["status"] = "PARTIAL"  # Existing postings prevent a supported absence.
        else:
            item["status"] = "MISSING_SETTLEMENT"
            query = dict(file=LEDGER, filter=dict(order_item_id=key, entry_type="SALE"),
                         coverage=coverage, matches=0)
            findings.append(dict(**base, rule_id="REC-001", finding_id=f"REC-001:{key}",
                                 component="SALE", expected=net, actual=None, delta=None,
                                 expected_fee=None, actual_fee=None, classification=item["status"],
                                 absence_query=query, reason="Covered, overdue and no SALE.",
                                 review_note="Unpaid exposure pending review. A later credit may appear."))
        return item

    # Check the sale and fee subtotal only. Other postings stay in signed payout totals.
    if len(by_type["SALE"]) != 1 or total(by_type["SALE"]) != money(order["item_proceeds"]):
        return item
    if any(not by_type[k] for k in FEES):
        item["status"] = "PARTIAL"
        return item
    actual = total(by_type["SALE"]) + sum(total(by_type[k]) for k in FEES)
    item["actual"] = actual
    if not card:
        item["status"] = "UNKNOWN_EXPECTED"
        return item
    item.update(delta=net - actual, fees={})
    tolerance = money(context["amount_tolerance"])
    for kind, label in FEES.items():
        charged = -total(by_type[kind])
        difference = charged - scheduled[kind]
        if difference > tolerance:
            status = "UNDERPAYMENT"
            # Correct just this fee against the observed subtotal. Never charge
            # the entire item delta twice if both components are overpriced.
            findings.append(dict(**base, rule_id="REC-002", finding_id=f"REC-002:{key}:{kind}",
                                 component=kind, expected=actual + difference, actual=actual,
                                 delta=difference, expected_fee=scheduled[kind], actual_fee=charged,
                                 classification=status, absence_query=None,
                                 reason=f"{label} exceeds card by {difference:.2f}.",
                                 review_note="Fee comparison only. No recovery established."))
        elif difference < -tolerance:
            status = "OVERPAYMENT"
        else:
            status = "WITHIN_TOLERANCE" if difference else "MATCHED"
        item["fees"][kind] = dict(expected=scheduled[kind], actual=charged, delta=difference, status=status)
    statuses = {v["status"] for v in item["fees"].values()}
    item["status"] = next(s for s in ("UNDERPAYMENT", "OVERPAYMENT", "WITHIN_TOLERANCE", "MATCHED")
                          if s in statuses)
    return item


def reconcile(files: dict[str, bytes], manifest: dict) -> Run:
    """Reconcile canonical CSV bytes in memory. Never read labels or paths."""
    with localcontext() as ctx:
        ctx.prec = 38
        return _run(files, manifest)


def _run(files, manifest):
    fields = ("RULES_VERSION", "coverage_start", "coverage_end", "as_of", "amount_tolerance",
              "return_allowance")
    if not COLUMNS.keys() <= files.keys() or not set(fields) <= manifest.keys():
        raise ValueError("missing input file or configuration")
    config = {k: manifest[k] for k in fields}
    if money(config["return_allowance"]) < 0:
        raise ValueError("invalid return allowance")
    if (config["RULES_VERSION"] != RULES_VERSION or money(config["amount_tolerance"]) < 0
            or day(config["coverage_start"]) >= day(config["coverage_end"])):
        raise ValueError("invalid rule version, tolerance or coverage")
    day(config["as_of"])
    declared = manifest.get("row_counts", {}).get(LEDGER)
    if declared is not None and (type(declared) is not int or declared < 0):
        raise ValueError("invalid declared ledger count")
    config["declared_ledger_rows"] = declared
    config["sha256"] = {k: sha256(files[k]).hexdigest() for k in COLUMNS}
    config["run_id"] = sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
    summary = dict(context=config, counts={}, issues=[], currency="INR")
    orders, ledger, bank, card = [load(name, files[name], summary)
                                  for name in (ORDERS, LEDGER, BANK, CARD)]
    payout_controls(ledger, bank, summary)
    postings = group(ledger, "order_item_id")
    rates = group(card, "category")
    blocked = {x["order_item_id"] for x in summary["issues"]
               if x["file"] == LEDGER and x["kind"] == "quarantined"}
    # A short export or a rejected posting without an item key cannot prove absence.
    short = declared is not None and summary["counts"][LEDGER]["loaded"] < declared
    summary["absence_check_incomplete"] = short or any(not key.strip() for key in blocked)
    items, findings = {}, []
    for source in sorted(orders, key=lambda r: r["fields"]["order_item_id"]):
        order = source["fields"]
        key = order["order_item_id"]
        uncertain = key in blocked or (summary["absence_check_incomplete"] and not postings[key])
        items[key] = check_item(source, postings[key], rates[order["category"]], config,
                                uncertain, findings)
    unresolved = check_returns(orders, postings, items, config, blocked, findings)
    summary.update(unverified_returns=unresolved, unverified_return_count=len(unresolved),
                   unverified_debit_count=sum(len(e["debit_rows"]) for e in unresolved))
    for finding in findings:
        finding.setdefault("return_id", None)
    summary["unmatched_entry_ids"] = [
        r["fields"]["entry_id"] for r in ledger if r["fields"]["order_item_id"] not in items
    ]
    summary["by_status"] = dict(Counter(v["status"] for v in items.values()))
    summary["by_rule"] = {rule: sum(f["rule_id"] == rule for f in findings)
                          for rule in ("REC-001", "REC-002", "REC-006")}
    supported = [f for f in findings if f["evidence_state"] == "SUPPORTED"]
    # Fee components and return events own disjoint posting types. Group one
    # impact per item and never add the whole item delta alongside its components.
    impacts = defaultdict(lambda: defaultdict(lambda: ZERO))
    charges = [f for f in supported if f["rule_id"] in ("REC-002", "REC-006") and f["delta"] > 0]
    for f in charges:
        impacts[f["impact_group"]][f["rule_id"]] += f["delta"]
    summary["overlap_items"] = sorted(k for k, v in impacts.items() if len(v) > 1)
    summary["overcharges_by_rule"] = {
        rule: sum((v.get(rule, ZERO) for v in impacts.values()), ZERO)
        for rule in ("REC-002", "REC-006")
    }
    summary["overcharges"] = sum((sum(v.values(), ZERO) for v in impacts.values()), ZERO)
    summary["shipping_overcharges"] = sum(
        (f["delta"] for f in charges if f["component"] == "SHIPPING_FEE"), ZERO)
    summary["unpaid_exposure_pending_review"] = sum(
        (f["expected_net"] for f in supported if f["rule_id"] == "REC-001"), ZERO)
    return Run(pd.DataFrame(findings, columns=COLUMNS_OUT, dtype=object), summary, items)
