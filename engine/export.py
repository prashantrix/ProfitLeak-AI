"""Value-only XLSX export of a single reconciliation run, with no filesystem staging."""
import re
from collections import defaultdict
from decimal import Decimal
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet._writer import WorksheetWriter
from openpyxl.writer.excel import ExcelWriter

from . import explain
from .inputs import AMOUNTS, CARD, COLUMNS, LEDGER, ORDERS, money

LIMITATIONS = ("Findings are candidates for human review. No dispute is sent. Real marketplace rules "
               "are unverified. The results do not establish a loss or a payment.")
MAX_SHEET_ROWS = 1_048_576
SOURCE_FIELDS = tuple(dict.fromkeys(k for name in (ORDERS, LEDGER, CARD) for k in COLUMNS[name].split()))
CONTROLS = re.compile(r"[\x00-\x09\x0b-\x1f\x7f-\x9f\ufffe\uffff]")
WRAP = Alignment(wrap_text=True, vertical="top")
HEADER = PatternFill("solid", fgColor="115D61")
BOLD = Font(name="Calibri", bold=True, color="FFFFFF")


class _MemoryWriter(ExcelWriter):
    """OpenPyXL 3.1.5 otherwise spools each sheet to disk even with a BytesIO archive."""

    def write_worksheet(self, ws):
        # Preserve the exact numeric XML token. The default %.16g path converts Decimal via float.
        for cell in ws._cells.values():
            if isinstance(cell.value, Decimal):
                cell._value = format(cell.value, "f")  # data_type stays numeric (t="n")
        with BytesIO() as buffer:
            writer = WorksheetWriter(ws, out=buffer)
            writer.write()
            ws._rels = writer._rels
            self._archive.writestr(ws.path[1:], buffer.getvalue())
        self.manifest.append(ws)


def _literal(value):
    # Escape the markers themselves so distinct CSV identifiers stay distinct.
    if value.startswith(("=", "+", "-", "@", "'", "\t", "\r", "\n")):
        value = "'" + value
    value = value.replace("\\", "\\\\")
    value = CONTROLS.sub(lambda m: f"\\u{ord(m[0]):04x}", value)
    if len(value) > 32767:
        raise ExportLimit("Excel export blocked. An escaped field exceeds 32,767 characters.")
    return value


def _write(cell, value):
    if isinstance(value, str):
        cell.value = _literal(value)
        cell.data_type = "s"
        cell.alignment = WRAP
    elif isinstance(value, Decimal):
        cell.value = value
        cell.number_format = "#,##0.00"
    elif type(value) is int:
        cell.value = value
    elif value is not None:
        raise TypeError("Unexpected report value type.")


def _sheet(book, title, headers, rows, widths=None):
    ws = book.create_sheet(title)
    ws.freeze_panes = "A2"
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.sheet_properties.tabColor = "115D61"
    ws.row_dimensions[1].height = 30
    for col, name in enumerate(headers, 1):
        cell = ws.cell(1, col)
        _write(cell, name)
        cell.font = BOLD
        cell.fill = HEADER
        ws.column_dimensions[get_column_letter(col)].width = (widths or {}).get(name, max(18, len(name) + 4))
    for index, values in enumerate(rows, 2):
        for col, value in enumerate(values, 1):
            if value is not None:
                _write(ws.cell(index, col), value)
    if ws.max_row == 1:
        _write(ws.cell(2, 1), "none")


def _summary(s, demo, run_date):
    ctx = s["context"]
    yield "Data source", "SYNTHETIC DEMO DATA" if demo else "Uploaded files · synthetic only"
    yield "Run date", run_date
    yield "Currency", s["currency"]
    fees = s["overcharges_by_rule"]
    yield "Overcharges", s["overcharges"], fees["REC-002"], fees["REC-006"]
    incomplete = s["absence_check_incomplete"]
    yield "Unpaid exposure pending review", "not determined" if incomplete else s["unpaid_exposure_pending_review"]
    yield "Absence check complete", "No" if incomplete else "Yes"
    yield "INSUFFICIENT", s["by_status"].get("INSUFFICIENT", 0)
    for issue in s["issues"]:
        if issue["kind"] == "quarantined":
            yield "Quarantined", f"{issue['file']} row {issue['row']} — {issue['reason']}"
    yield "What this does not prove", LIMITATIONS
    for key in ("RULES_VERSION", "run_id", "coverage_start", "coverage_end", "as_of"):
        yield key, ctx[key]
    yield "Coverage convention", "Start included, end excluded"
    yield "Fee rate card SHA-256", ctx["sha256"][CARD]
    for key in ("amount_tolerance", "return_allowance"):
        yield key, money(ctx[key])
    yield "Candidate counts by rule", "Findings"
    yield from s["by_rule"].items()
    yield "UNVERIFIED_RETURN", s["unverified_return_count"]
    yield "Input row counts", "Loaded rows"
    for name, counts in s["counts"].items():
        yield name, counts["loaded"]


def _findings(findings, cache):
    for f in findings:
        answer = cache.get(explain.cache_key(f)) if cache else None
        if not answer or answer["source"] != "AI-assisted, validated" or "status" in answer:
            answer = explain.rule_based(f)
        lines = [answer["summary"]]
        lines.extend(f"{o['text']} [{', '.join(o['evidence_ids'])}]" for o in answer.get("observations", ()))
        lines.extend(f"Hypothesis — {h['text']} Missing evidence — {h['missing_evidence']}"
                     for h in answer["hypotheses"])
        lines.extend(answer["limitations"])
        q = f["absence_query"]
        absence = None
        if q:
            filters = ", ".join(f"{k}={v}" for k, v in q["filter"].items())
            absence = (f"Q · {q['file']} · {filters} · [{q['coverage'][0]}, {q['coverage'][1]})"
                       f" · {q['matches']} matches")
        yield (f["finding_id"], f["rule_id"], f["RULES_VERSION"], f["order_item_id"],
               f["expected"], f["actual"], f["delta"], f["evidence_state"], answer["source"],
               "\n".join(lines), "\n".join(answer["recommended_checks"]), absence,
               f["component"], f["return_id"])


def _fields(row, keys):
    fields = row["fields"]
    for key in keys:
        value = fields.get(key)
        yield money(value) if value is not None and key in AMOUNTS else value


def _return_index(rows):
    # REC-006 findings for an item share the order and the same ordered ledger.
    # Preserve original E numbers so citations from the session still resolve.
    order = []
    events = defaultdict(list)
    for i, row in enumerate(rows, 1):
        fields = row["fields"]
        if row["file"] == ORDERS:
            order.append((i, row))
        elif fields.get("entry_type") in {"REFUND", "RETURN_DEDUCTION"}:
            events[fields["return_id"]].append((i, row))
    return order, events


def _evidence(findings):
    events_by_item = {}
    first_row = {}
    line = 1
    for f in findings:
        if f["rule_id"] == "REC-006":
            item = f["order_item_id"]
            if item not in events_by_item:
                events_by_item[item] = _return_index(f["evidence"])
            order, events = events_by_item[item]
            links = order + events[f["return_id"]]
        else:
            links = enumerate(f["evidence"], 1)
        seen = set()
        for i, row in links:
            fields = row["fields"]
            kind = fields.get("entry_type") or fields.get("status") or "RATE"
            if f["rule_id"] == "REC-002" and kind in {"REFUND", "RETURN_DEDUCTION"}:
                continue
            key = row["file"], row["row"]
            if key in seen:
                continue
            seen.add(key)
            line += 1
            source_line = first_row.setdefault(key, line)
            # Shared source fields appear once. Every finding retains its own citation.
            details = _fields(row, SOURCE_FIELDS) if source_line == line else ()
            yield (f["finding_id"], *key, kind, f"E{i}", source_line, *details)


def _unverified(s):
    for index, case in enumerate(s["unverified_returns"], 1):
        debits = {row["row"] for row in case["debit_rows"]}
        for row in case["evidence"]:
            movement = "DEBIT" if row["row"] in debits else "OFFSET"
            yield (case["classification"], f"UR-{index:06d}", movement, case["reason"],
                   row["file"], row["row"], *_fields(row, COLUMNS[LEDGER].split()))


def _controls(s, items):
    for name, counts in s["counts"].items():
        yield ("Input", name, counts["loaded"], counts["used"], counts["duplicate_export"], counts["quarantined"])
    yield "Total", "All payouts", None, None, None, None, s["ledger_total"], s["bank_total"]
    for ref, item in s["payouts"].items():
        yield "Payout", ref, None, None, None, None, item["ledger"], item["bank"], item["status"]
        for txn in item["transactions"]:
            yield "Bank transaction", ref, None, None, None, None, None, None, None, txn
    if not s["payouts"]:
        yield "Payout", "none"
    for entry in s["unmatched_entry_ids"] or ["none"]:
        yield "Unmatched entry", entry
    for item_id, item in items.items():
        # One amount row per item. Link rows carry no amounts, even for split settlements.
        yield ("Item", item_id, None, None, None, None, None, None, item["status"], None,
               item["expected"], item["actual"], item["delta"])
        for entry_id in item["entries"]:
            yield ("Item entry", item_id, None, None, None, None, None, None, None, None,
                   None, None, None, entry_id)
    if not items:
        yield "Item", "none"


class ExportLimit(ValueError):
    """A safe, user-facing reason why this run cannot be represented in Excel."""


def _sheets(result, demo, run_date, explanations):
    s = result.summary
    findings = result.findings.to_dict("records")
    yield ("Summary", ("Metric", "Value", "REC-002", "REC-006"), _summary(s, demo, run_date),
           {"Metric": 36, "Value": 68})
    yield ("Findings",
           ("finding_id", "rule", "RULES_VERSION", "order_item_id", "expected", "actual", "delta",
            "evidence_state", "explanation_source", "explanation", "review_checks", "absence_query",
            "component", "return_id"), _findings(findings, explanations),
           {"finding_id": 38, "explanation_source": 25, "explanation": 72, "review_checks": 50,
            "absence_query": 48, "component": 24})
    yield ("Evidence", ("finding_id", "file", "csv_row", "record_type", "evidence_id", "source_line", *SOURCE_FIELDS),
           _evidence(findings), {"finding_id": 38, "file": 24, "record_type": 24, "entry_type": 24})
    yield ("Unverified returns", ("classification", "case_id", "movement", "exclusion_reason",
                                   "file", "csv_row", *COLUMNS[LEDGER].split()),
           _unverified(s), {"classification": 26, "file": 24, "entry_type": 24, "exclusion_reason": 48})
    yield ("Control totals",
           ("section", "file_or_id", "loaded", "used", "duplicate_export", "quarantined",
            "ledger", "bank", "status", "transaction_id", "expected", "actual", "delta", "entry_id"),
           _controls(s, result.items),
           {"section": 22, "file_or_id": 30, "transaction_id": 36})


def preflight(result, *, demo, run_date, explanations=None):
    """Validate the same projected rows used by the writer, before creating any cells."""
    for title, headers, rows, _ in _sheets(result, demo, run_date, explanations):
        for line, row in enumerate(rows, 2):  # Include the header in Excel's row limit.
            if line > MAX_SHEET_ROWS:
                raise ExportLimit(
                    f"Excel export blocked. {title} exceeds the {MAX_SHEET_ROWS:,} row limit "
                    "including the header. Review the run in the app."
                )
            for name, value in zip(headers, row):
                if isinstance(value, str):
                    _literal(value)  # Length can grow during escaping.
                elif isinstance(value, Decimal):
                    # Ignore insignificant trailing zeros, but cap the integer magnitude too.
                    if (not value.is_finite() or value.adjusted() >= 15
                            or any(value.as_tuple().digits[15:])):
                        raise ExportLimit(
                            f"Excel export blocked. {title} ({name}) exceeds Excel's 15 significant "
                            "digit limit. Review the original amounts in the app."
                        )


def build_report(result, *, demo, run_date, explanations=None):
    """Return XLSX bytes. Metadata and validated answers come from the current UI session."""
    preflight(result, demo=demo, run_date=run_date, explanations=explanations)
    book = Workbook()
    book.remove(book.active)
    for sheet in _sheets(result, demo, run_date, explanations):
        _sheet(book, *sheet)
    with BytesIO() as output:
        with ZipFile(output, "w", ZIP_DEFLATED) as archive:
            _MemoryWriter(book, archive).write_data()
        return output.getvalue()
