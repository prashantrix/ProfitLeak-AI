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
TRIM = {"reference", "category", "status", "entry_type", "currency"}
ENUMS = {"status": DELIVERED | {"PENDING", "CANCELLED"}, "entry_type": TYPES, "currency": {"INR"}}
AMOUNTS = {"item_proceeds", "amount", "commission_percent", "shipping_fee"}
DATES = {"order_date", "delivery_date", "settlement_date", "txn_date", "effective_from", "effective_to"}


class CSVValidationError(ValueError):
    """Blocking file errors. Each message can be displayed independently."""

    def __init__(self, messages):
        self.messages = messages
        super().__init__("\n".join(messages))


def message(name, row, column, fix):
    return f"{name}, row {row}, column {column}: {fix}"


def reject(name, row, column, fix):
    raise CSVValidationError([message(name, row, column, fix)])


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
    if not raw:
        reject(name, 1, "header", "empty file. Supply a CSV header and data rows.")
    if len(raw) > 20 * 1024 * 1024 or b"\0" in raw:
        reject(name, 1, "file", "Supply UTF-8 CSV without binary content, at most 20 MiB.")
    required = COLUMNS[name].split()
    number = 1
    header = []
    try:
        text = raw.decode("utf-8-sig")
        reader = csv.reader(StringIO(text, newline=""), strict=True)
        header = next(reader, [])
        if not header or len(header) > 200 or reader.line_num != 1:
            reject(name, 1, "header", "Supply one header line with 1 to 200 columns.")
        for label, count in Counter(header).items():
            if count > 1:
                column = label if label in required else header.index(label) + 1
                reject(name, 1, column, "Remove the duplicate header or rename the extra column.")
        for field in required:
            if field not in header:
                reject(name, 1, field, f"Supply the required column {field}.")
        for number, row in enumerate(reader, 2):
            if number > 100_001:
                reject(name, number, "record", "Limit the file to 100,000 data rows.")
            if len(row) != len(header) or reader.line_num != number:
                col = header[len(row)] if len(row) < len(header) else "record"
                reject(name, number, col if col in required else "record",
                       f"Supply a complete single-line record with {len(header)} fields. "
                       "Remove thousands separators from decimal amounts.")
        if number == 1:
            reject(name, 2, "record", "Header has no records. Supply at least one data row.")
        frame = pd.read_csv(StringIO(text), dtype=str, na_filter=False, skip_blank_lines=False,
                            usecols=required)
        if len(frame) != number - 1:
            reject(name, number, "record", "Row count mismatch. Re-export complete CSV records.")
    except UnicodeError as exc:
        reject(name, raw.count(b"\n", 0, exc.start) + 1, "record", "Save the file as UTF-8 CSV.")
    except csv.Error:
        reject(name, number + 1 if header else 1, "record",
               "Fix CSV quoting and supply a complete single-line record.")
    except pd.errors.ParserError:
        reject(name, number, "record", "Re-export complete CSV records with valid quoting.")
    records = frame[required].to_dict("records")
    errors = []
    for i, record in enumerate(records, 2):
        for field, value in record.items():
            if field.endswith("_id") or field in TRIM:
                record[field] = value.strip()
        for column, fix in cell_errors(record):
            errors.append(message(name, i, column, fix))
    if errors:
        raise CSVValidationError(errors)
    return records


def cell_errors(r):
    valid_dates = True
    for column, value in r.items():
        if column in ENUMS and value not in ENUMS[column]:
            choices = ", ".join(sorted(ENUMS[column]))
            yield column, f"Invalid value {ascii(value[:40])}. Use exactly one of {choices}."
        if column in DATES:
            if column == "delivery_date" and not value and r["status"] not in DELIVERED:
                continue
            try:
                day(value)
            except ValueError:
                valid_dates = False
                yield column, "Invalid or ambiguous date. Use a real date in YYYY-MM-DD format."
        if column in AMOUNTS:
            try:
                amount = money(value)
            except ValueError:
                yield column, ("Use a plain decimal with up to two fractional digits, "
                               "without separators, symbols or parentheses. Use - for negatives.")
                continue
            if column != "amount" and amount < 0:
                yield column, "Supply a nonnegative value."
            if column == "commission_percent" and amount > 100:
                yield column, "Use a rate between 0 and 100."
    if valid_dates and r.get("delivery_date") and not r["order_date"] <= r["delivery_date"] <= "9999-12-17":
        yield "delivery_date", "Use a date on or after the order with room for the 14-day deadline."
    if valid_dates and "effective_to" in r and r["effective_to"] <= r["effective_from"]:
        yield "effective_to", "Use an end date after effective_from."
    if "effective_from" in r and not r["category"]:
        yield "category", "Supply a nonempty rate category."


def load(name, raw, summary):
    records = parse(name, raw)
    key = KEY.get(name)
    freq = Counter(r[key] for r in records) if key else {}
    first, conflicts = {}, set()
    if name == LEDGER:
        for r in records:
            if first.setdefault(r[key], r) != r:
                conflicts.add(r[key])
    used, seen = [], set()
    counts = dict(loaded=len(records), used=0, duplicate_export=0, quarantined=0)
    for i, r in enumerate(records, 2):
        identity = r[key] if key else r["category"]
        try:
            if identity in conflicts or (name in (ORDERS, BANK) and freq[identity] > 1):
                raise ValueError(f"conflicting {key}")
            for field, value in r.items():
                if not value and field not in {"delivery_date", "return_id", "narration"}:
                    raise ValueError(f"Missing {field}. Supply the required key.")
        except ValueError as exc:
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
    if name in (LEDGER, BANK):
        # Stable posting order for evidence and reason text. Preserve actual CSV positions.
        used.sort(key=lambda row: row["fields"][key])
    return used


def validation_errors(files: dict[str, bytes]) -> list[str]:
    """Collect blocking CSV errors across files without running financial rules."""
    errors = []
    for name in COLUMNS:
        try:
            parse(name, files.get(name))
        except CSVValidationError as exc:
            errors.extend(exc.messages)
    return errors
