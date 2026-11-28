"""Check a redacted Nasiko preflight evidence packet without making model calls."""

import argparse
import json
import re
import sys
from decimal import Decimal, localcontext
from pathlib import Path
from typing import Any


REF = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,127}")
AMOUNT = re.compile(r"(?:0|[1-9][0-9]*)(?:\.[0-9]+)?")
ARMS = {"cheap", "premium"}


def _ref(value: object) -> bool:
    return isinstance(value, str) and REF.fullmatch(value) is not None


def _amount(value: object) -> bool:
    return isinstance(value, str) and len(value) <= 80 and AMOUNT.fullmatch(value) is not None


def _assess_arm(arm: dict[str, Any]) -> dict[str, Any]:
    name = arm["name"]
    expected_model = arm["expected_model"]
    evidence = arm.get("evidence")
    result = {"arm": name, "status": "unavailable"}
    if not isinstance(evidence, dict) or evidence.get("status") != "completed":
        return result | {"reason": "preflight_not_completed"}
    if evidence.get("config_id") != arm["expected_config_id"]:
        return result | {"reason": "config_mismatch"}
    if evidence.get("effective_model") != expected_model:
        return result | {"reason": "effective_model_mismatch"}
    if evidence.get("fallback_state") != "not_used":
        return result | {"reason": "fallback_used_or_unknown"}
    trace = evidence.get("trace_id")
    if not _ref(trace):
        return result | {"reason": "missing_trace"}
    rows = evidence.get("usage_rows")
    if not isinstance(rows, list) or not rows or len(rows) > 1000:
        return result | {"reason": "missing_or_invalid_usage_rows"}

    row_ids = []
    amount_strings = []
    for row in rows:
        if not isinstance(row, dict) or not _ref(row.get("row_id")):
            return result | {"reason": "missing_ledger_reference"}
        if row.get("trace_id") != trace:
            return result | {"reason": "usage_trace_mismatch"}
        if row.get("effective_model") != expected_model:
            return result | {"reason": "usage_model_mismatch"}
        if row.get("price_state") != "settled" or row.get("estimated") is not False:
            return result | {"reason": "unsettled_or_estimated_price"}
        if row.get("currency") != "USD" or not _amount(row.get("amount")):
            return result | {"reason": "invalid_amount_or_currency"}
        row_ids.append(row["row_id"])
        amount_strings.append(row["amount"])

    if len(row_ids) != len(set(row_ids)):
        return result | {"reason": "duplicate_usage_row"}
    with localcontext() as context:
        # Input lengths are capped above. Preserve every decimal digit through summation.
        context.prec = 164
        amount = sum((Decimal(value) for value in amount_strings), Decimal(0))
    return {
        "arm": name,
        "status": "settled",
        "config_id": arm["expected_config_id"],
        "effective_model": expected_model,
        "trace_id": trace,
        "ledger_row_ids": row_ids,
        "amount": format(amount, "f"),
        "currency": "USD",
    }


def assess_preflight(packet: object) -> dict[str, Any]:
    """Validate shape, identity and lineage. An operator authenticates the export."""
    if not isinstance(packet, dict) or type(packet.get("schema_version")) is not int or packet["schema_version"] != 1:
        raise ValueError("Expected a version 1 evidence packet")
    provenance = packet.get("source")
    if provenance not in ("synthetic", "router_export") or not _ref(packet.get("workspace_ref")):
        raise ValueError("Expected provenance and an opaque workspace reference")
    arms = packet.get("arms")
    if not isinstance(arms, list) or len(arms) != 2 or any(not isinstance(arm, dict) for arm in arms):
        raise ValueError("Expected exactly two arm records")
    if any(arm.get("name") not in ("cheap", "premium") for arm in arms) or {arm["name"] for arm in arms} != ARMS:
        raise ValueError("Expected one cheap and one premium arm")
    for field in ("expected_config_id", "expected_model"):
        if not all(_ref(arm.get(field)) for arm in arms) or arms[0][field] == arms[1][field]:
            raise ValueError("Each arm needs a distinct expected config and effective model reference")

    harness = packet.get("harness")
    ready = (
        isinstance(harness, dict) and harness.get("state") == "ready"
        and _ref(harness.get("runner_version")) and _ref(harness.get("evidence_ref"))
    )
    results = [_assess_arm(arm) for arm in sorted(arms, key=lambda value: value["name"])]
    reasons = []
    if not ready:
        reasons.append("harness_unverified")
    if any(result["status"] != "settled" for result in results):
        reasons.append("incomplete_arms")
    else:
        first, second = results
        if first["trace_id"] == second["trace_id"]:
            reasons.append("duplicate_arm_trace")
        if set(first["ledger_row_ids"]) & set(second["ledger_row_ids"]):
            reasons.append("duplicate_usage_across_arms")
    status = "incomplete" if reasons else "ready_for_review"
    if not reasons and provenance == "synthetic":
        status = "fixture_only"
    return {"schema_version": 1, "source": provenance, "status": status, "reasons": reasons, "arms": results}


def _unique_object(entries: list[tuple[str, Any]]) -> dict[str, Any]:
    value = dict(entries)
    if len(value) != len(entries):
        raise ValueError("Evidence packet contains duplicate JSON fields")
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    args = parser.parse_args()
    try:
        with args.evidence.open("rb") as source:
            raw = source.read(2_000_001)
        if len(raw) > 2_000_000:
            raise ValueError("Evidence packet exceeds the 2 MB limit")
        try:
            packet = json.loads(raw, object_pairs_hook=_unique_object)
        except (json.JSONDecodeError, UnicodeError, RecursionError):
            raise ValueError("Evidence packet must contain valid JSON") from None
        report = assess_preflight(packet)
    except OSError:
        print("Unable to read the evidence packet", file=sys.stderr)
        return 2
    except ValueError as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return {"ready_for_review": 0, "incomplete": 1, "fixture_only": 3}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
