import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from cut_in_control.canonical import canonical_digest, canonical_json
from cut_in_control.replay_contracts import PUBLIC_RECORDS, PrivateGraderManifest


ROOT = Path(__file__).resolve().parents[3]
FIXTURE = json.loads((ROOT / "contracts/examples/replay-v1.json").read_text())


@pytest.mark.parametrize("name", PUBLIC_RECORDS)
def test_public_fixture_round_trip_and_digest(name: str) -> None:
    source = FIXTURE["records"][name]
    model = PUBLIC_RECORDS[name].model_validate_json(json.dumps(source))
    wire = model.model_dump(mode="json")
    assert wire == source
    assert canonical_digest(wire) == FIXTURE["digests"][name]


@pytest.mark.parametrize("groups", [["group-b", "group-a"], ["group-a", "group-a"], ["bad id"]])
def test_group_identity_rejects_noncanonical_values(groups: list[str]) -> None:
    wire = FIXTURE["records"]["VariantIdentity"] | {"group_ids": groups}
    with pytest.raises(ValidationError):
        PUBLIC_RECORDS["VariantIdentity"].model_validate(wire)


def test_empty_group_identity_cannot_name_a_nonempty_patch() -> None:
    variant = FIXTURE["records"]["VariantIdentity"]
    with pytest.raises(ValidationError):
        PUBLIC_RECORDS["VariantIdentity"].model_validate(variant | {"patch_digest": variant["base_digest"]})


def test_public_schema_rejects_private_fields_at_any_depth() -> None:
    task = FIXTURE["records"]["PublicTask"]
    with pytest.raises(ValidationError):
        PUBLIC_RECORDS["PublicTask"].model_validate(task | {"reference_fix_digest": task["task_digest"]})
    with pytest.raises(ValidationError):
        PUBLIC_RECORDS["PublicTask"].model_validate(
            task | {"bounds": task["bounds"] | {"provider_key": "redacted-fixture"}}
        )

    schema = (ROOT / "apps/web/src/contracts/replay-v1.schema.json").read_text()
    for private_field in ("PrivateGraderManifest", "reference_fix_digest", "assertion_ids", "overlay_digest"):
        assert private_field not in schema

    private = PrivateGraderManifest.model_validate({
        "schema_version": 1, "task_digest": task["task_digest"], "base_digest": task["base_digest"],
        "overlay_digest": task["task_digest"], "reference_fix_digest": task["task_digest"],
        "assertion_ids": ["assertion-fixture"], "stability_policy_ref": "policy-fixture",
        "qualification_refs": ["run-fixture"],
    })
    with pytest.raises(ValidationError):
        PUBLIC_RECORDS["PublicTask"].model_validate(private.model_dump())


def test_money_requires_settled_ledger_evidence() -> None:
    cost = FIXTURE["records"]["CostEvidence"]
    pending = {"status": "unavailable", "reason": "missing-ledger-row"}
    assert PUBLIC_RECORDS["CostEvidence"].model_validate(cost | {"price": pending}).price.reason
    with pytest.raises(ValidationError):
        PUBLIC_RECORDS["CostEvidence"].model_validate(cost | {"price": pending | {"amount": "0"}})
    for amount in (0, -1, "1e-2", "02", "-0", "NaN"):
        with pytest.raises(ValidationError):
            PUBLIC_RECORDS["CostEvidence"].model_validate(cost | {"price": cost["price"] | {"amount": amount}})
    with pytest.raises(ValidationError):
        PUBLIC_RECORDS["CostEvidence"].model_validate(cost | {"price": cost["price"] | {"ledger_row_id": ""}})


def test_unknown_version_and_result_state_rejected() -> None:
    attempt = FIXTURE["records"]["Attempt"]
    with pytest.raises(ValidationError):
        PUBLIC_RECORDS["Attempt"].model_validate(attempt | {"schema_version": 2})
    with pytest.raises(ValidationError):
        PUBLIC_RECORDS["Attempt"].model_validate(attempt | {"result": {"status": "running", "grade": "resolved"}})


@pytest.mark.parametrize("value", [0.5, 9_007_199_254_740_992, {"é": 1}, {"key\n": 1}, "\ud800"])
def test_canonical_json_rejects_nonportable_values(value: object) -> None:
    with pytest.raises(ValueError):
        canonical_json(value)


@pytest.mark.parametrize(("name", "changes", "reason"), [
    ("ProbeSuite", {"probes": [FIXTURE["records"]["ProbeSuite"]["probes"][0]] * 2}, "unique"),
    ("PatchVariant", {"variant_digest": FIXTURE["records"]["PatchVariant"]["checkout_digest"]}, "does not match"),
    ("PatchVariant", {"probes": [FIXTURE["records"]["PatchVariant"]["probes"][0]] * 2}, "unique"),
    ("Selection", {"tested_variants": 0}, "measured trial"),
    ("Selection", {"tested_variants": FIXTURE["records"]["Selection"]["scheduled_variants"] + 1}, "cannot exceed"),
    ("Attempt", {"checkpoint_id": None}, "requires a checkpoint"),
    ("Attempt", {"arm": "baseline"}, "independent start"),
    ("Report", {"complete_cases": FIXTURE["records"]["Report"]["eligible_cases"] + 1}, "coverage"),
])
def test_contradictory_lineage_and_coverage_rejected(name: str, changes: dict, reason: str) -> None:
    with pytest.raises(ValidationError, match=reason):
        PUBLIC_RECORDS[name].model_validate(FIXTURE["records"][name] | changes)
