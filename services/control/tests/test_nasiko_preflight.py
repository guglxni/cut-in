import json

import pytest

from cut_in_control.nasiko_preflight import assess_preflight, main


def _arm(name: str, model: str) -> dict:
    return {
        "name": name, "expected_config_id": f"config-{name}", "expected_model": model,
        "evidence": {
            "status": "completed", "config_id": f"config-{name}", "effective_model": model,
            "trace_id": f"trace-{name}", "fallback_state": "not_used",
            "usage_rows": [{
                "row_id": f"row-{name}", "trace_id": f"trace-{name}", "effective_model": model,
                "price_state": "settled", "estimated": False, "currency": "USD", "amount": "0.0001",
            }],
        },
    }


@pytest.fixture
def packet() -> dict:
    return {
        "schema_version": 1, "source": "synthetic", "workspace_ref": "fixture-workspace",
        "harness": {"state": "ready", "runner_version": "opencode-fixture", "evidence_ref": "fixture-harness"},
        "arms": [_arm("cheap", "provider/model-cheap"), _arm("premium", "provider/model-premium")],
    }


def test_exact_settled_sum_and_zero(packet: dict) -> None:
    rows = packet["arms"][0]["evidence"]["usage_rows"]
    rows.append(rows[0] | {"row_id": "row-second", "amount": "0.000000000000000000000000000000001"})
    packet["arms"][1]["evidence"]["usage_rows"][0]["amount"] = "0.000"
    result = assess_preflight(packet)
    assert result["status"] == "fixture_only"
    assert result["arms"][0]["amount"] == "0.000100000000000000000000000000001"
    assert result["arms"][1]["amount"] == "0.000"


@pytest.mark.parametrize(("field", "bad", "reason"), [
    ("status", "pending", "preflight_not_completed"),
    ("config_id", "config-other", "config_mismatch"),
    ("effective_model", "provider/other", "effective_model_mismatch"),
    ("fallback_state", "used", "fallback_used_or_unknown"),
    ("fallback_state", None, "fallback_used_or_unknown"),
    ("trace_id", None, "missing_trace"),
    ("usage_rows", [], "missing_or_invalid_usage_rows"),
])
def test_incomplete_arm_preserves_reason(packet: dict, field: str, bad: object, reason: str) -> None:
    packet["arms"][0]["evidence"][field] = bad
    result = assess_preflight(packet)
    assert result["status"] == "incomplete"
    assert result["arms"][0] == {"arm": "cheap", "status": "unavailable", "reason": reason}


@pytest.mark.parametrize(("field", "bad", "reason"), [
    ("trace_id", "trace-other", "usage_trace_mismatch"),
    ("effective_model", "provider/other", "usage_model_mismatch"),
    ("price_state", "pending", "unsettled_or_estimated_price"),
    ("estimated", True, "unsettled_or_estimated_price"),
    ("currency", "EUR", "invalid_amount_or_currency"),
    ("amount", 0, "invalid_amount_or_currency"),
])
def test_rejects_unreconciled_usage(packet: dict, field: str, bad: object, reason: str) -> None:
    packet["arms"][0]["evidence"]["usage_rows"][0][field] = bad
    assert assess_preflight(packet)["arms"][0]["reason"] == reason


def test_rejects_duplicate_rows_and_unverified_harness(packet: dict) -> None:
    first, second = (arm["evidence"] for arm in packet["arms"])
    second["usage_rows"][0]["row_id"] = first["usage_rows"][0]["row_id"]
    packet["harness"] = {"state": "unavailable"}
    assert assess_preflight(packet)["reasons"] == ["harness_unverified", "duplicate_usage_across_arms"]
    first["usage_rows"].append(first["usage_rows"][0])
    assert assess_preflight(packet)["arms"][0]["reason"] == "duplicate_usage_row"


def test_rejects_same_model_for_both_arms(packet: dict) -> None:
    packet["arms"][1]["expected_model"] = packet["arms"][0]["expected_model"]
    with pytest.raises(ValueError, match="distinct"):
        assess_preflight(packet)


def test_refuses_to_count_one_trace_for_both_models(packet: dict) -> None:
    first, second = (arm["evidence"] for arm in packet["arms"])
    second["trace_id"] = first["trace_id"]
    second["usage_rows"][0]["trace_id"] = first["trace_id"]
    assert assess_preflight(packet)["reasons"] == ["duplicate_arm_trace"]


def test_cli_keeps_fixture_and_operator_export_distinct(packet: dict, tmp_path, monkeypatch, capsys) -> None:
    evidence = tmp_path / "fixture.json"
    monkeypatch.setattr("sys.argv", ["nasiko_preflight", str(evidence)])
    evidence.write_text(json.dumps(packet))
    assert main() == 3
    assert json.loads(capsys.readouterr().out)["status"] == "fixture_only"

    packet["source"] = "router_export"
    packet["unexpected_private_value"] = "not part of the summary"
    evidence.write_text(json.dumps(packet))
    assert main() == 0
    summary = capsys.readouterr().out
    assert json.loads(summary)["status"] == "ready_for_review"
    assert "unexpected_private_value" not in summary


def test_cli_rejects_duplicate_json_fields(tmp_path, monkeypatch, capsys) -> None:
    evidence = tmp_path / "fixture.json"
    monkeypatch.setattr("sys.argv", ["nasiko_preflight", str(evidence)])
    evidence.write_text('{"schema_version":1,"schema_version":2}')
    assert main() == 2
    assert "duplicate JSON fields" in capsys.readouterr().err
