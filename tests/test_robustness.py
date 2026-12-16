"""D04. Transform only disposable copies. Never read answer labels for matching."""
import csv
import hashlib
import json
import random
import shutil
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

import engine
from engine.inputs import BANK, CARD, COLUMNS, LEDGER, ORDERS

DATA = Path("datasets/synthetic")
CONFIG = json.loads((DATA / "demo/manifest.json").read_bytes())
BASELINES = {
    "golden": "04a7d37064b3f0063cd5a76a4a855771fb39d4873c5e3642c2211140007acb89",
    "demo": "62119e37a3033294e65a149ad2b1b71021eae5473e4666b816c0f9619d8e8247",
    "heldout": "240f7a99953c477436d84ce7e79c3d51ef912a8a24f565609d0d10879b5a6258",
    "heldout2": "2e60e2a0f0c8d910a12940ed1922da89f6c0dee17479cf74b10dffeebdaad9b8",
}


def read(root):
    return {name: (root / name).read_bytes() for name in COLUMNS}


@pytest.mark.parametrize("name", BASELINES)
def test_complete_export_bytes(name):
    if name == "golden":
        root = Path("tests/fixtures/golden")
        manifest = {k: CONFIG[k] for k in ("coverage_start", "coverage_end", "as_of",
                                           "RULES_VERSION", "amount_tolerance", "return_allowance")}
    else:
        root = DATA / name
        manifest = json.loads((root / "manifest.json").read_bytes())
    raw = engine.reconcile(read(root), manifest).to_json().encode()
    assert hashlib.sha256(raw).hexdigest() == BASELINES[name], "SILENT_DIFFERENCE"


@pytest.fixture
def demo():
    with TemporaryDirectory() as tmp:
        yield shutil.copytree(DATA / "demo", Path(tmp) / "demo")


def table(path):
    return list(csv.reader(StringIO(path.read_bytes().decode("utf-8-sig"))))


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as out:
        csv.writer(out, lineterminator="\n").writerows(rows)


def findings(result):
    # File hashes and source locations must describe the actual input.
    report = json.loads(result.to_json())
    for row in report["findings"]:
        assert row.pop("run_id") == result.summary["context"]["run_id"]
        for source in row["evidence"]:
            source.pop("row")
    return json.dumps(report["findings"], sort_keys=True).encode()


@pytest.fixture(scope="module")
def baseline():
    return engine.reconcile(read(DATA / "demo"), CONFIG)


def identical(demo, baseline):
    files = read(demo)
    result = engine.reconcile(files, CONFIG)
    assert findings(result) == findings(baseline), "SILENT_DIFFERENCE"
    for key in ("overcharges", "unpaid_exposure_pending_review", "by_rule"):
        assert result.summary[key] == baseline.summary[key], "SILENT_DIFFERENCE"
    # Verify the fields excluded from the identity comparison independently.
    assert result.summary["context"]["sha256"] == {
        k: hashlib.sha256(v).hexdigest() for k, v in files.items()}
    assert result.summary["context"]["run_id"] != baseline.summary["context"]["run_id"]
    sources = {name: table(demo / name) for name in COLUMNS}
    for evidence in result.findings.evidence:
        for r in evidence:
            rows = sources[r["file"]]
            original = dict(zip(rows[0], rows[r["row"] - 1]))
            assert {k: original[k].strip() for k in r["fields"]} == r["fields"]
    return result


@pytest.mark.parametrize("case", ["shuffle", "crlf", "bom", "extra", "reorder", "trim"])
def test_identical(demo, baseline, case):
    for name in COLUMNS:
        path = demo / name
        rows = table(path)
        if case == "shuffle":
            data = rows[1:]
            random.Random(42).shuffle(data)
            rows[1:] = data
        elif case == "crlf":
            path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
            continue
        elif case == "bom":
            path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes())
            continue
        elif case == "extra":
            for i, row in enumerate(rows):
                row.insert(1, "unused" if not i else f"ignore {i}")
        elif case == "reorder":
            rows = [row[::-1] for row in rows]
        else:
            for i, field in enumerate(rows[0]):
                if field.endswith("_id") or field in {"reference", "category", "status", "entry_type", "currency"}:
                    for row in rows[1:]:
                        row[i] = f" \t{row[i]}  "
        write(path, rows)
    result = identical(demo, baseline)
    assert result.summary["bank_total"] == baseline.summary["bank_total"]
    assert result.summary["payouts"] == baseline.summary["payouts"]
    assert result.summary["counts"] == baseline.summary["counts"]


def clear_error(demo, name, row, column, advice):
    files = read(demo)
    with pytest.raises(ValueError) as error:
        engine.reconcile(files, CONFIG)
    assert type(error.value).__name__ == "CSVValidationError"
    messages = engine.validation_errors(files)
    assert isinstance(messages, list) and all(isinstance(m, str) for m in messages)
    assert str(error.value) == "\n".join(messages)
    assert any(all(part in m for part in (name, f"row {row},", f"column {column}:", advice))
               for m in messages), messages[:2]


@pytest.mark.parametrize("name,field,value,advice", [
    (LEDGER, "entry_type", "sale", "sale"),
    (ORDERS, "status", "delivered", "delivered"),
    (ORDERS, "order_date", "15/09/2026", "ambiguous"),
    (LEDGER, "settlement_date", "09/15/2026", "ambiguous"),
    (BANK, "txn_date", "01/02/2026", "YYYY-MM-DD"),
    (CARD, "effective_from", "01/02/2026", "ambiguous"),
    (ORDERS, "item_proceeds", "4,334.62", "decimal"),
    (LEDGER, "amount", "₹4334.62", "decimal"),
    (LEDGER, "amount", "(325.10)", "decimal"),
    (BANK, "amount", "$123", "decimal"),
    (LEDGER, "currency", "USD", "INR"),
])
def test_bad_cell(demo, name, field, value, advice):
    path = demo / name
    rows = table(path)
    rows[1][rows[0].index(field)] = value
    write(path, rows)
    clear_error(demo, name, 2, field, advice)


def test_all_bad_rows(demo):
    rows = table(demo / LEDGER)
    for n, value in enumerate(("1,000.00", "₹15", "(10)"), start=1):
        rows[n][rows[0].index("amount")] = value
    write(demo / LEDGER, rows)
    clear_error(demo, LEDGER, 2, "amount", "decimal")
    errors = engine.validation_errors(read(demo))
    assert len(errors) == 3 and all(f"row {i}," in msg for i, msg in enumerate(errors, 2))


@pytest.mark.parametrize("case,row,column,advice", [
    ("empty", 1, "header", "empty"), ("header-only", 2, "record", "no records"),
    ("missing", 1, "amount", "required"), ("duplicate", 1, "amount", "duplicate"),
    ("currency", 2, "currency", "INR"), ("truncated", 4158, "currency", "complete"),
])
def test_bad_file(demo, case, row, column, advice):
    path = demo / LEDGER
    rows = table(path)
    if case == "empty":
        rows = []
    elif case == "header-only":
        rows = rows[:1]
    elif case == "missing":
        index = rows[0].index("amount")
        for record in rows:
            record.pop(index)
    elif case == "duplicate":
        rows[0][1] = "amount"
    elif case == "currency":
        for record in rows[1:]:
            record[6] = "USD"
    if case == "truncated":
        # Cut the real export before the last row's currency, without a final newline.
        path.write_bytes(path.read_bytes().rsplit(b",INR,", 1)[0])
    else:
        write(path, rows)
    clear_error(demo, LEDGER, row, column, advice)


def test_unmatched(demo, baseline):
    path = demo / LEDGER
    rows = table(path)
    orphan = rows[1].copy()
    orphan[0], orphan[3] = "extra-entry", "absent-item"
    write(path, [*rows, orphan])
    result = identical(demo, baseline)
    assert result.summary["unmatched_entry_ids"] == ["extra-entry"]
    assert result.summary["counts"][LEDGER]["used"] == baseline.summary["counts"][LEDGER]["used"] + 1
    assert engine.validation_errors(read(demo)) == []


def test_reassigned_reference(demo, baseline):
    path = demo / LEDGER
    rows = table(path)
    rows[1][3] = rows[1][3].lower()
    write(path, rows)
    result = identical(demo, baseline)
    assert result.summary["unmatched_entry_ids"] == [rows[1][0]]
    assert result.items[rows[2][3]]["status"] == "PARTIAL"


def test_multiple_files_and_quoted_truncation(demo):
    files = read(demo)
    files[LEDGER] += b'E1,"incomplete'
    files[ORDERS] = files[ORDERS].replace(b"DELIVERED", b"delivered", 1)
    messages = engine.validation_errors(files)
    assert len(messages) == 2
    assert "orders.csv, row 2, column status:" in messages[0]
    assert "settlements.csv, row 4159, column record:" in messages[1]
    assert "complete" in messages[1]
    with pytest.raises(engine.CSVValidationError, match="delivered"):
        engine.reconcile(files, CONFIG)


def test_combined_valid_variations(demo, baseline):
    for name in COLUMNS:
        path = demo / name
        rows = table(path)
        for index, row in enumerate(rows):
            row.reverse()
            row.append("unused" if not index else str(index))
        write(path, rows)
        path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes().replace(b"\n", b"\r\n"))
    identical(demo, baseline)
    assert engine.validation_errors(read(demo)) == []
