"""Bounded SYNTHETIC CSV ingestion. Row 1 is the header, then logical records."""
import csv
import re
from collections import Counter
from datetime import date
from decimal import Decimal
from io import StringIO

import pandas as pd

ORDERS = "orders.csv"
LEDGER = "settlements.csv"
BANK = "bank_transactions.csv"
CARD = "fee_rate_card.csv"
COLUMNS = {
    ORDERS: "order_id order_item_id order_date delivery_date status category item_proceeds currency",
    LEDGER: "entry_id payout_id settlement_date order_item_id entry_type amount currency return_id",
    BANK: "txn_id txn_date amount currency reference narration",
    CARD: "category effective_from effective_to commission_percent shipping_fee",
}
KEY = {ORDERS: "order_item_id", LEDGER: "entry_id", BANK: "txn_id"}
DELIVERED = {"DELIVERED", "RETURNED_FULL", "RETURNED_PARTIAL"}
TYPES = {"SALE", "COMMISSION_FEE", "SHIPPING_FEE", "REFUND", "RETURN_DEDUCTION"}


def money(text):
    if not isinstance(text, str) or not re.fullmatch(r"-?[0-9]{1,15}(?:\.[0-9]{1,2})?", text):
        raise ValueError("invalid decimal")
    return Decimal(text)


def day(text):
    if not isinstance(text, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        raise ValueError("invalid ISO date")
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise ValueError("invalid calendar date") from None


def parse(name, raw):
    if not raw or len(raw) > 20 * 1024 * 1024 or b"\0" in raw:
        raise ValueError(f"{name} empty, oversized or binary")
    try:
        text = raw.decode("utf-8-sig")
        reader = csv.reader(StringIO(text, newline=""), strict=True)
        header = next(reader, [])
        if sorted(header) != sorted(COLUMNS[name].split()):
            raise ValueError(f"{name} requires the canonical columns")
        n = 0
        for n, row in enumerate(reader, 1):
            if n > 100_000 or len(row) != len(header) or reader.line_num != n + 1:
                raise ValueError(f"{name} invalid record layout or row limit")
        if not n:
            raise ValueError(f"{name} has no records")
        frame = pd.read_csv(StringIO(text), dtype=str, na_filter=False, skip_blank_lines=False)
        if len(frame) != n:
            raise ValueError(f"{name} record count mismatch")
    except (UnicodeError, csv.Error, pd.errors.ParserError):
        raise ValueError(f"{name} malformed UTF-8 CSV") from None
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    return frame.to_dict("records"), lines


def validate(name, r):
    if name != CARD and r["currency"] != "INR":
        raise ValueError("non-INR currency")
    for key, value in r.items():
        if key not in {"delivery_date", "return_id", "narration"} and (
            not value or value != value.strip()
        ):
            raise ValueError(f"invalid {key}")
    if name == ORDERS:
        placed = day(r["order_date"])
        if r["status"] not in DELIVERED | {"PENDING", "CANCELLED"} or money(r["item_proceeds"]) < 0:
            raise ValueError("invalid status or proceeds")
        if r["delivery_date"] or r["status"] in DELIVERED:
            delivered = day(r["delivery_date"])
            if delivered < placed or delivered > date.max.replace(day=17):
                raise ValueError("invalid delivery date")
    elif name == CARD:
        if (day(r["effective_from"]) >= day(r["effective_to"])
                or not 0 <= money(r["commission_percent"]) <= 100 or money(r["shipping_fee"]) < 0):
            raise ValueError("invalid rate card")
    elif name == BANK:
        day(r["txn_date"])
        money(r["amount"])
    else:
        day(r["settlement_date"])
        money(r["amount"])
        if r["entry_type"] not in TYPES:
            raise ValueError("unsupported posting")


def load(name, raw, summary):
    records, lines = parse(name, raw)
    key = KEY.get(name)
    freq = Counter(r[key] for r in records) if key else {}
    first, conflicts = {}, set()
    if name == LEDGER:
        for i, r in enumerate(records, 1):
            if first.setdefault(r[key], lines[i]) != lines[i]:
                conflicts.add(r[key])
    used, seen = [], set()
    counts = dict(loaded=len(records), used=0, duplicate_export=0, quarantined=0)
    for i, r in enumerate(records, 2):
        identity = r[key] if key else r["category"]
        try:
            if identity in conflicts or (name in (ORDERS, BANK) and freq[identity] > 1):
                raise ValueError(f"conflicting {key}")
            validate(name, r)
        except ValueError as exc:
            if name == CARD:
                raise ValueError(f"invalid rate card row {i}") from None
            kind, reason = "quarantined", str(exc)
        else:
            if name != LEDGER or identity not in seen:
                seen.add(identity)
                used.append({"file": name, "row": i, "fields": r})
                continue
            kind, reason = "duplicate_export", "identical entry_id and record"
        counts[kind] += 1
        summary["issues"].append(dict(file=name, row=i, id=identity, kind=kind, reason=reason,
                                      order_item_id=r.get("order_item_id"), payout_id=r.get("payout_id")))
    counts["used"] = len(used)
    summary["counts"][name] = counts
    return used
