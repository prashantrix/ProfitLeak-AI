"""Read-only explanations. The provider can prioritize approved wording and cite local evidence."""
import hashlib
import json
import os
import secrets
from copy import deepcopy

from jsonschema import Draft202012Validator, ValidationError


# Each possible cause is paired with the information needed to investigate it and a check.
GUIDANCE = {
    "REC-001": (
        ("A later payout may include the item.", "Statements after the coverage end.",
         "Confirm in the seller portal whether a later payout includes this item."),
        ("The export may omit a posting.", "The complete settlement statement.",
         "Compare the export interval and item ID with the portal statement."),
        ("The posting may use a different reference.", "An item-to-posting reference map.",
         "Look up the original order in the portal and verify its settlement reference."),
    ),
    "REC-002": (
        ("A different fee schedule may have been applied.", "The applicable fee schedule.",
         "Compare the effective rate card on the delivery date with the portal fee breakdown."),
        ("A correction may be pending.", "Subsequent adjustment entries.",
         "Search later settlements for a credit against this charge."),
        ("The category mapping may differ.", "The original item classification.",
         "Check the item category against the category used on the rate card."),
    ),
    "REC-006": (
        ("A deduction may have been posted again.", "The individual debit authorizations.",
         "Trace each distinct debit to the return and refund in the portal."),
        ("A reversal may appear later.", "Subsequent reversal entries.",
         "Search later statements for a reversal linked to this return."),
        ("Separate returns may share a reference in the export.", "The original return history.",
         "Compare the return references on each debit with the original return records."),
    ),
}
LIMITS = {
    "REC-001": "The covered statement cannot establish whether a later payment arrived.",
    "REC-002": "The comparison depends on the supplied rate card.",
    "REC-006": "The comparison depends on the configured allowance and return links.",
}


def rule_based(f):
    rule = f["rule_id"]
    if rule == "REC-001":
        summary = ("The settlement deadline passed with no matching sale in the covered statement. "
                   f"Expected net ₹{f['expected_net']:,.2f} is pending review. Payment is unknown.")
    else:
        if rule == "REC-006":
            subject, basis = "Net deductions for the verified return", "return allowance"
        else:
            subject = "Commission" if f["component"] == "COMMISSION_FEE" else "Shipping"
            basis = "scheduled fee"
        summary = (f"{subject} came to ₹{f['actual_fee']:,.2f}, exceeding the {basis} "
                   f"of ₹{f['expected_fee']:,.2f} by ₹{f['delta']:,.2f}.")
    choices = GUIDANCE[rule][:2]
    return {
        "source": "Rule-based", "summary": summary,
        "hypotheses": [{"label": "Hypothesis", "text": cause, "missing_evidence": missing}
                       for cause, missing, _ in choices],
        "recommended_checks": [check for _, _, check in choices],
        "limitations": [LIMITS[rule]],
    }


def public_mode():
    return os.getenv("PROFITLEAK_PUBLIC") == "1"


def configured():
    return all(os.getenv(k, "").strip() for k in ("OPENAI_API_KEY", "OPENAI_MODEL"))


def cache_key(f):
    encoded = json.dumps(f, sort_keys=True, default=str).encode()
    return f["finding_id"], hashlib.sha256(encoded).hexdigest()


def _payload(f):
    rule = f["rule_id"]
    refs = []
    for i, row in enumerate(f["evidence"], 1):
        fields = row["fields"]
        kind = fields.get("entry_type")
        if kind is None or (rule == "REC-002" and kind == f["component"]):
            refs.append(f"E{i}")  # Order, rate card where applicable, and the fee being reviewed.
        elif (rule == "REC-006" and kind in ("REFUND", "RETURN_DEDUCTION")
              and fields["return_id"] == f["return_id"]):
            refs.append(f"E{i}")
    if rule == "REC-001":
        facts = [("The delivery and rate card support an expected net payout.", refs),
                 ("The covered search found no matching sale.", ["Q"])]
        values = {"expected_net": str(f["expected_net"]), "matches": f["absence_query"]["matches"]}
    else:
        if rule == "REC-006":
            observation = "Net deductions for a verified return exceeded the allowance beyond tolerance."
        elif f["component"] == "COMMISSION_FEE":
            observation = "The commission exceeded the scheduled charge beyond tolerance."
        else:
            observation = "Shipping exceeded the scheduled charge beyond tolerance."
        facts = [(observation, refs)]
        values = {name: str(f[name]) for name in ("expected_fee", "actual_fee", "delta")}
    return {"rule_id": rule, "alias": secrets.token_hex(8), "values": values,
            "observations": [{"text": text, "evidence_ids": ids} for text, ids in facts]}


def _schema(payload):
    def record(**fields):
        return {"type": "object", "properties": fields, "required": list(fields),
                "additionalProperties": False}

    def options(values):
        return {"type": "string", "enum": list(values)}

    def array(items):
        return {"type": "array", "items": items, "minItems": 1}

    rule = payload["rule_id"]
    facts = payload["observations"]
    causes, missing, checks = zip(*GUIDANCE[rule])
    return record(
        observations=array(record(text=options(o["text"] for o in facts),
                                  evidence_ids=array(options(i for o in facts for i in o["evidence_ids"])))),
        hypotheses=array(record(label=options(["Hypothesis"]), text=options(causes),
                                missing_evidence=options(missing))),
        recommended_checks=array(options(checks)),
        limitations=array(options([LIMITS[rule]])),
    )


def _request(payload, schema):
    from openai import APITimeoutError, OpenAI

    instruction = (
        "Prioritize a review of this synthetic finding. Copy each observation with its exact evidence IDs. "
        "Select the most relevant hypothesis and its corresponding missing evidence, then order the "
        "most useful checks. Use only the supplied choices. Never calculate or write amounts."
    )
    try:
        with OpenAI(timeout=20, max_retries=0, base_url="https://api.openai.com/v1") as client:
            completion = client.chat.completions.create(
                model=os.environ["OPENAI_MODEL"], store=False,
                messages=[{"role": "system", "content": instruction},
                          {"role": "user", "content": json.dumps(payload)}],
                response_format={"type": "json_schema", "json_schema": {
                    "name": "finding_explanation", "strict": True, "schema": schema}},
            )
    except APITimeoutError:
        raise TimeoutError from None
    choice = completion.choices[0]
    if choice.finish_reason == "stop" and not choice.message.refusal:
        return choice.message.content


def _unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError
    return result


def _validate(raw, payload, schema):
    if not isinstance(raw, str) or len(raw) > 32000:
        raise ValueError
    data = json.loads(raw, object_pairs_hook=_unique)
    # Closed vocabularies exclude all model-authored numbers, links and outcome claims.
    Draft202012Validator(schema).validate(data)
    facts = payload["observations"]
    if len(data["observations"]) != len(facts) or any(o not in data["observations"] for o in facts):
        raise ValueError
    pairs = {(cause, missing) for cause, missing, _ in GUIDANCE[payload["rule_id"]]}
    if any((h["text"], h["missing_evidence"]) not in pairs for h in data["hypotheses"]):
        raise ValueError
    return data


def explain(f, provider=None):
    fallback = rule_based(f)
    unavailable = fallback | {"status": "AI unavailable"}
    if not configured():
        return unavailable | {"reason": "Local API key or model is missing."}
    if f["evidence_state"] != "SUPPORTED":
        return unavailable | {"reason": "Evidence is incomplete."}
    payload = _payload(f)
    schema = _schema(payload)
    if public_mode():
        return unavailable | {"reason": "Public demo uses rule-based explanations only."}
    try:
        raw = (provider or _request)(deepcopy(payload), deepcopy(schema))
    except TimeoutError:
        return unavailable | {"reason": "The request timed out."}
    except Exception:
        return unavailable | {"reason": "The provider request failed."}
    try:
        data = _validate(raw, payload, schema)
    except (ValueError, RecursionError, ValidationError):
        return fallback | {"status": "AI output rejected", "reason": "Response failed format or evidence checks."}
    return data | {"source": "AI-assisted, validated", "summary": fallback["summary"]}
