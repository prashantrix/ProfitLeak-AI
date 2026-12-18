"""D05 exercises the actual Streamlit widgets against synthetic CSV bytes."""
import json
import os
from io import BytesIO
from pathlib import Path
import tempfile
import tomllib
from unittest.mock import patch

import pytest
from openpyxl import load_workbook
from streamlit.delta_generator import DeltaGenerator
from streamlit.testing.v1 import AppTest

import engine
from engine.inputs import BANK, CARD, COLUMNS, LEDGER, ORDERS

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "datasets/synthetic/demo"
GOLDEN = ROOT / "tests/fixtures/golden"


def app():
    return AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()


def run(at):
    at.button(key="run").click().run()
    assert not at.exception
    return at


def upload(at, files):
    at.radio(key="source").set_value("Upload my files").run()
    assert len(at.file_uploader) == 4
    for widget, name in zip(at.file_uploader, COLUMNS, strict=True):
        widget.upload("../../outside.csv", files[name], "text/csv")
    at.run()
    assert not at.exception
    return at


def contents(root):
    return {name: (root / name).read_bytes() for name in COLUMNS}


def text(at):
    return "\n".join(str(e.value) for group in
                     (at.text, at.markdown, at.info, at.error, at.caption, at.code, at.warning)
                     for e in group)


def test_plain_language_first_screen():
    at = app()
    assert not at.exception
    assert any(h.value == "What this does" for h in at.subheader)
    page = text(at)
    assert "The demo data is fictional" in page and "possible underpayments" in page
    for name in ("Missing payout (REC-001)", "Wrong fee charged (REC-002)",
                 "Extra deduction on a return (REC-006)"):
        assert name in page
    assert "payout window has passed and no payment entry exists" in page
    assert "Start here" in page and "Evidence for finding" in page
    terms = next(e for e in at.expander if e.label == "Glossary")
    for term in ("Settlement", "Ledger entry", "Bank credit", "Commission",
                 "Delta", "Unpaid exposure", "Evidence"):
        assert f"**{term}**" in text(terms)


def test_demo_exact_totals_and_explicit_run():
    at = app()
    assert not at.metric and not at.exception
    assert "SYNTHETIC DEMO DATA" in text(at)
    expected = engine.reconcile(contents(DEMO), json.loads((DEMO / "manifest.json").read_bytes()))
    with patch("engine.reconcile", wraps=engine.reconcile) as calls:
        run(at)
        s = expected.summary
        assert [m.label for m in at.metric] == [
            "Possible overcharges", "Payouts not found yet", "Findings to review"]
        assert [m.value for m in at.metric] == [
            f"₹{s['overcharges']:,.2f}", f"₹{s['unpaid_exposure_pending_review']:,.2f}",
            str(len(expected.findings))]
        assert "₹143.32" in text(at) and "₹160.00" in text(at)
        assert "pending review, may be paid later" in text(at)
        assert "SYNTHETIC DEMO DATA" in text(at)
        assert "recoverable" not in text(at).lower()
        assert at.session_state["result"].to_json() == expected.to_json()
        at.selectbox(key="rule").select("REC-006").run()
        assert calls.call_count == 1
        at.text_input(key="tolerance").set_value("1.01").run()
        assert not at.metric and calls.call_count == 1


@pytest.mark.parametrize("rule,required", [
    ("REC-001", {ORDERS, CARD}),
    ("REC-002", {ORDERS, CARD, LEDGER}),
    ("REC-006", {ORDERS, LEDGER}),
])
def test_evidence(rule, required):
    at = run(app())
    at.selectbox(key="rule").select(rule).run()
    assert not at.exception
    selected = at.selectbox[-1].value
    rows = at.session_state["result"].findings
    finding = rows[rows.finding_id == selected].iloc[0]
    assert finding.rule_id == rule
    table = next(d.value for d in at.dataframe if "Key fields" in d.value.columns)
    assert required <= set(table["File"])
    assert list(zip(table["File"], table["Row"])) == [
        (r["file"], r["row"]) for r in finding.evidence]
    output = text(at)
    assert selected in output and "synthetic-1" in output
    if rule == "REC-001":
        assert "0 matches" in output and "SALE" in output and LEDGER in output
    else:
        assert f"{finding.delta:,.2f}" in output
    if rule == "REC-006":
        assert "REFUND" in table.to_string() and "RETURN_DEDUCTION" in table.to_string()
    at.selectbox[-1].select_index(1).run()
    assert not at.exception and at.selectbox[-1].value != selected
    assert at.selectbox[-1].value in text(at)


@pytest.mark.parametrize("public", [False, True], ids=["normal", "public"])
def test_demo_modes(monkeypatch, public):
    if public:
        monkeypatch.setenv("PROFITLEAK_PUBLIC", "1")
    at = app()
    banner = "Public demo, synthetic data only"
    assert not at.exception and (banner in text(at)) == public
    assert "Demo dataset (SYNTHETIC)" in (text(at) if public else at.radio(key="source").options)
    if public:
        assert not at.radio and not at.file_uploader and "Upload my files" not in text(at)
    run(at)
    assert [m.value for m in at.metric] == ["₹303.32", "₹27,056.77", "35"]
    assert (banner in text(at)) == public
    if public:
        assert not at.radio and not at.file_uploader
    else:
        at.radio(key="source").set_value("Upload my files").run()
        assert len(at.file_uploader) == 4 and not at.metric
        run(upload(at, contents(GOLDEN)))
        assert at.metric[0].value == "₹25.00"
        monkeypatch.setenv("PROFITLEAK_PUBLIC", "1")
        at.run()
        assert not at.file_uploader and not at.radio and banner in text(at)
        assert not at.metric and "result" not in at.session_state


def test_incomplete_corrupt_and_no_stale_result():
    at = run(app())
    at.radio(key="source").set_value("Upload my files").run()
    assert not at.metric and at.button(key="run").disabled
    assert "SYNTHETIC DEMO DATA" not in text(at)
    files = contents(GOLDEN)
    files[LEDGER] = files[LEDGER].replace(b",SALE,", b",sale,", 1)
    with patch("engine.reconcile") as detector:
        run(upload(at, files))
        detector.assert_not_called()
    assert "settlements.csv, row 2, column entry_type" in text(at)
    assert "sale" in text(at) and not at.metric
    assert all(w.value is None for w in at.file_uploader)


def test_engine_failure_is_safe():
    with patch("engine.reconcile", side_effect=RuntimeError("private diagnostic")):
        at = run(app())
    assert at.error and not at.metric
    assert "private diagnostic" not in text(at) and "Traceback" not in text(at)


def test_valid_zero_findings_and_new_upload():
    files = contents(GOLDEN)
    files[ORDERS] = files[ORDERS].replace(b"DELIVERED", b"CANCELLED", 1)
    files[LEDGER] = files[LEDGER].replace(b"-25.00", b"-20.00", 1)
    files[LEDGER] = b"\n".join(row for row in files[LEDGER].splitlines()
                                if not row.startswith(b"E09,")) + b"\n"
    files[BANK] = files[BANK].replace(b"300.00", b"325.00", 1)
    at = run(upload(app(), files))
    assert [m.value for m in at.metric] == ["₹0.00", "₹0.00", "0"]
    assert "No candidate findings" in text(at)
    assert all(w.value is None for w in at.file_uploader)
    at.file_uploader[0].upload("new.csv", files[ORDERS], "text/csv").run()
    assert not at.metric and not at.exception


def test_unverified_debit_rows():
    files = contents(GOLDEN)
    files[LEDGER] = files[LEDGER].replace(b"RETURN_DEDUCTION,-20.00,INR,R3",
                                         b"RETURN_DEDUCTION,-20.00,INR,")
    at = run(upload(app(), files))
    assert at.metric[0].value == "₹5.00"
    assert any("UNVERIFIED_RETURN" in e.label and "excluded from totals" in e.label
               for e in at.expander)
    assert any("E08" in d.value.to_string() and "E09" in d.value.to_string() for d in at.dataframe)


def test_settings_and_filters():
    at = app()
    at.text_input(key="allowance").set_value("39.00").run()
    run(at)
    assert at.metric[0].value == "₹143.32"
    at.selectbox(key="state").select("PARTIAL").run()
    assert "No findings match" in text(at)
    at.text_input(key="tolerance").set_value("1,25").run()
    run(at)
    assert at.error and not at.metric


def test_numeric_sort_and_controls():
    at = run(app())
    at.selectbox(key="sort").select("Largest delta").run()
    assert not at.exception
    s = at.session_state["result"].summary
    table = next(d.value for d in at.dataframe if "finding_id" in d.value.columns)
    assert table.iloc[0]["delta"] == "20.00" and table.iloc[-1]["delta"] == "—"
    assert at.selectbox[-1].value == table.iloc[0]["finding_id"]
    counts = next(d.value for d in at.dataframe if "Loaded" in d.value.columns)
    assert len(counts) == 4
    for _, row in counts.iterrows():
        assert row["Loaded"] == row["Used"] + row["Duplicate export"] + row["Quarantined"]
    assert f"₹{s['bank_total']:,.2f}" in text(at)
    assert "Unmatched entries 0" in text(at)
    next(b for b in at.button if b.label == "Clear results").click().run()
    assert not at.metric and not at.exception


def snapshot(root):
    entries = {}
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in {".git", ".pytest_cache", ".venv", ".venv-d01"}]
        for name in [*dirs, *files]:
            path = Path(base) / name
            entries[path] = path.stat().st_mtime_ns
    return entries


def test_no_run_files(tmp_path, monkeypatch):
    config = tomllib.loads((ROOT / ".streamlit/config.toml").read_text())
    assert config["server"]["maxUploadSize"] == 20
    assert config["client"]["showErrorDetails"] == "none"
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    for key in ("TMP", "TEMP", "TMPDIR"):
        monkeypatch.setenv(key, str(tmp_path))
    at = app()
    before = snapshot(ROOT), snapshot(tmp_path)
    run(at)
    run(upload(at, contents(GOLDEN)))
    assert at.metric[0].value == "₹25.00"
    assert (snapshot(ROOT), snapshot(tmp_path)) == before


def test_offline_guidance_and_full_rows(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with patch("engine.explain._request") as request:
        at = run(app())
        assert "Rule-based" in text(at) and "AI unavailable" in text(at)
        assert "Hypothesis" in text(at) and "What to check next" in text(at)
        assert all(b.label != "Ask AI to explain" for b in at.button)
        assert any(e.label == "Key fields · full source rows" for e in at.expander)
        assert "E1 · orders.csv" in text(at) and "order_item_id = " in text(at)
        assert sum(s.label == "Evidence for finding" for s in at.selectbox) == 1
        request.assert_not_called()


def test_explanation_click_cache_and_reset(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "offline-sentinel")
    monkeypatch.setenv("OPENAI_MODEL", "test-only")

    def response(payload, schema):
        p = schema["properties"]
        h = p["hypotheses"]["items"]["properties"]
        return json.dumps(dict(observations=payload["observations"],
                               hypotheses=[{k: v["enum"][0] for k, v in h.items()}],
                               recommended_checks=p["recommended_checks"]["items"]["enum"][:1],
                               limitations=p["limitations"]["items"]["enum"]))

    with patch("engine.explain._request", side_effect=response) as request:
        at = run(app())
        before = at.session_state["result"].to_json()
        request.assert_not_called()
        next(b for b in at.button if b.label == "Ask AI to explain").click().run()
        assert "AI-assisted, validated" in text(at) and "Rule-based" in text(at)
        at.selectbox[-1].select_index(1).run()
        assert "AI-assisted" not in text(at)
        request.side_effect = None
        request.return_value = "bad JSON"
        next(b for b in at.button if b.label == "Ask AI to explain").click().run()
        assert "AI output rejected" in text(at) and "Rule-based" in text(at)
        at.selectbox[-1].select_index(0).run()
        assert "AI-assisted, validated" in text(at) and request.call_count == 2
        assert len(at.session_state["explanations"]) == 2
        assert at.session_state["result"].to_json() == before
        run(at)
        assert not at.session_state["explanations"] and request.call_count == 2
        next(b for b in at.button if b.label == "Clear results").click().run()
        assert "explanations" not in at.session_state and not at.exception


def test_deferred_download_and_session_guidance(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "offline-sentinel")
    monkeypatch.setenv("OPENAI_MODEL", "test-only")
    from engine import export

    button = DeltaGenerator.download_button
    downloads = []

    def capture(widget, label, **kwargs):
        assert label == "Download Excel report" and kwargs["on_click"] == "ignore"
        assert kwargs["file_name"] == "ProfitLeak-report.xlsx"
        downloads.append(kwargs["data"])
        return button(widget, label, **kwargs)

    def valid(payload, schema):
        p = schema["properties"]
        fields = p["hypotheses"]["items"]["properties"]
        return json.dumps(dict(observations=payload["observations"],
                               hypotheses=[{k: v["enum"][-1] for k, v in fields.items()}],
                               recommended_checks=p["recommended_checks"]["items"]["enum"][-1:],
                               limitations=p["limitations"]["items"]["enum"]))

    def download():
        book = load_workbook(BytesIO(downloads[-1]()))
        sheet = iter(book["Findings"].values)
        headers = next(sheet)
        return {r[0]: dict(zip(headers, r)) for r in sheet}

    monkeypatch.setattr(DeltaGenerator, "download_button", capture)
    with patch("engine.export.build_report", wraps=export.build_report) as build, \
            patch("engine.explain._request", side_effect=valid) as request:
        at = run(app())
        assert export.LIMITATIONS in text(at)
        assert downloads and callable(downloads[-1])
        selected = at.selectbox[-1].value
        next(b for b in at.button if b.label == "Ask AI to explain").click().run()
        assert "AI-assisted, validated" in text(at)
        build.assert_not_called()
        rows = download()
        assert rows[selected]["explanation_source"] == "AI-assisted, validated"
        cached = next(iter(at.session_state["explanations"].values()))
        assert cached["hypotheses"][0]["text"] in rows[selected]["explanation"]
        assert rows[selected]["review_checks"] == cached["recommended_checks"][0]
        assert len(rows) == len(at.session_state["result"].findings)
        assert all(row["explanation_source"] == "Rule-based" for k, row in rows.items() if k != selected)
        request.assert_called_once()
        at.selectbox[-1].select_index(1).run()
        request.side_effect = None
        request.return_value = "invalid JSON"
        next(b for b in at.button if b.label == "Ask AI to explain").click().run()
        assert "AI output rejected" in text(at)
        assert download()[at.selectbox[-1].value]["explanation_source"] == "Rule-based"
        run(at)
        assert download()[selected]["explanation_source"] == "Rule-based"
        assert build.call_count == 3 and request.call_count == 2


def test_unsafe_excel_amount_blocks_download_only():
    files = contents(GOLDEN)
    files[ORDERS] = files[ORDERS].replace(b"200.00,INR", b"999999999999999.99,INR", 1)
    with patch.object(DeltaGenerator, "download_button") as button:
        at = run(upload(app(), files))
        assert at.metric and "Excel export blocked" in text(at) and "15 significant" in text(at)
        button.assert_not_called()
        at.radio(key="source").set_value("Demo dataset (SYNTHETIC)").run()
        run(at)
        assert "Excel export blocked" not in text(at)
        button.assert_called_once()


def test_sheet_limit_shows_warning_without_download():
    with patch("engine.export.MAX_SHEET_ROWS", 30), patch.object(DeltaGenerator, "download_button") as button:
        at = run(app())
        assert at.metric and "Excel export blocked" in text(at) and "30 row limit" in text(at)
        button.assert_not_called()


def test_public_reruns_are_offline(monkeypatch):
    monkeypatch.setenv("PROFITLEAK_PUBLIC", "1")
    monkeypatch.setenv("OPENAI_API_KEY", "offline-sentinel")
    monkeypatch.setenv("OPENAI_MODEL", "test-only")
    with patch("engine.explain._request") as provider:
        at = app()
        selected = set()
        for _ in range(3):
            run(at)
            selected.add(at.selectbox[-1].value)
            assert "Rule-based" in text(at)
            assert all(b.label != "Ask AI to explain" for b in at.button)
        assert len(selected) == 1
        provider.assert_not_called()
