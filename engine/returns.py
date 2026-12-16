"""REC-006 uses only deduplicated postings and the pinned synthetic contract."""
from collections import defaultdict
from urllib.parse import quote

from .inputs import money


def check_returns(orders, postings, items, context, blocked, findings):
    sources = {r["fields"]["order_item_id"]: r for r in orders}
    allowance = money(context["return_allowance"])
    tolerance = money(context["amount_tolerance"])
    start, end = context["coverage_start"], context["coverage_end"]
    unresolved = []
    for key in sorted(postings):
        events = defaultdict(list)
        refunds = defaultdict(list)
        for row in postings[key]:
            fields = row["fields"]
            kind, rid = fields["entry_type"], fields["return_id"]
            if kind == "REFUND":
                refunds[rid].append(row)
            elif kind == "RETURN_DEDUCTION":
                # Blank identifiers cannot establish that two postings belong together.
                events[(rid, "" if rid.strip() else fields["entry_id"])].append(row)
        if not events and not refunds:
            continue
        source, item = sources.get(key), items.get(key)
        returned = source and source["fields"]["status"] in {"RETURNED_PARTIAL", "RETURNED_FULL"}
        covered = key not in blocked and all(
            start <= r["fields"]["settlement_date"] < end
            and r["fields"]["settlement_date"] <= context["as_of"]
            for r in postings[key]
        )
        verified = {rid for rid in refunds if rid.strip() and returned and covered}
        complete = len(verified) == len(refunds) and all(rid in verified for rid, _ in events)
        if item is not None:
            item["verified_return_ids"] = sorted(verified)
            # Keep D02 fee comparisons separate from the complete item net.
            if complete and item["actual"] is not None:
                item["actual"] = sum(money(r["fields"]["amount"]) for r in postings[key])
                if item["expected"] is not None:
                    refund_total = sum(money(r["fields"]["amount"]) for rows in refunds.values()
                                       for r in rows)
                    item["expected"] += refund_total - allowance * len(verified)
                    item["delta"] = item["expected"] - item["actual"]
            else:
                item.update(expected=None, actual=None, delta=None)
                if events and not complete:
                    item["status"] = "UNVERIFIED_RETURN"
        for (rid, _), rows in sorted(events.items()):
            debits = [r for r in rows if money(r["fields"]["amount"]) < 0]
            if rid not in verified:
                unresolved.append(dict(classification="UNVERIFIED_RETURN", evidence_state="PARTIAL",
                                       order_item_id=key, return_id=rid, debit_rows=debits,
                                       evidence=rows, reason="Missing or uncertain return link or coverage"))
                continue
            # Positive movements with this same item and event offset debits.
            charged = -sum(money(r["fields"]["amount"]) for r in rows)
            excess = charged - allowance
            if excess <= tolerance:
                continue
            ids = [r["fields"]["entry_id"] for r in debits]
            reason = f"Return {rid} exceeds allowance by {excess:.2f}."
            if len(ids) == 2 and all(-money(r["fields"]["amount"]) == allowance for r in rows):
                reason = f"{ids[0]} and {ids[1]} charge {rid} twice."
            # Restore only this event's excess to the observed net. Even when
            # the full item net is unknown, the verified charge remains measurable.
            actual = item["actual"]
            expected = actual + excess if actual is not None else None
            findings.append(dict(
                finding_id=f"REC-006:{quote(key, safe='')}:{quote(rid, safe='')}",
                rule_id="REC-006", RULES_VERSION=context["RULES_VERSION"], order_item_id=key,
                return_id=rid, component="RETURN_DEDUCTION", expected=expected, actual=actual,
                delta=excess, expected_net=item["expected"], expected_fee=allowance, actual_fee=charged,
                classification="EXCESS_RETURN_DEDUCTION", evidence_state="SUPPORTED",
                evidence=[source, *postings[key]], coverage=[start, end], absence_query=None,
                reason=reason, impact_group=key, run_id=context["run_id"],
                review_note="Excess over the permitted charge for this return only.",
            ))
            item["status"] = "EXCESS_RETURN_DEDUCTION"
    return unresolved
