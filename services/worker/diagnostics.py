"""Project terminal worker observations into a stable public reason and opaque evidence digests."""

import re


# First matching category wins. Within a category the stable code orders competing observations.
CATEGORIES = (
    ("invalid", frozenset({
        "patch_does_not_apply", "patch_too_large", "checkpoint_mismatch", "unverified_suite",
        "prohibited_harness_edit", "unsupported_file_mode", "binary_change", "test_edit",
        "invalid_probe", "invalid_probe_suite", "path_escape", "malformed_report",
        "different_inputs", "different_starting_state", "different_models", "duplicate_cost_row",
        "collection_error", "fixed_collection_error", "missing_ids", "missing_or_unbound_grade",
    })),
    ("unstable", frozenset({"flaky", "flaky_probe", "unstable"})),
    ("limit", frozenset({"timeout", "resource", "variant_limit", "group_limit"})),
    ("unsupported", frozenset({
        "unsupported_test_runner", "unsupported_test_roots", "unsupported_workspaces",
        "no_tests_directory", "unlocked_dependencies", "no_project_file", "unreadable_project_file",
        "unsupported_encoding", "non_textual_group",
    })),
    ("measured_failure", frozenset({"assertions_failed", "fixed_checks_failed", "visible_probe_failed"})),
    ("ineligible", frozenset({
        "no_code_change", "no_test_change", "no_fail_to_pass", "no_probes", "no_improvement",
        "baseline_mismatch", "full_only", "equivalent", "no_preservation_probe", "no_reproduction_probe",
    })),
    ("unavailable", frozenset({
        "infrastructure", "unknown_runner_status", "missing_probe", "patch_not_captured",
        "model_unobserved", "missing_price", "incomplete_pair", "empty_manifest", "unrecognized_state",
    })),
)
KNOWN = frozenset().union(*(codes for _, codes in CATEGORIES))
HEX = re.compile(r"(?:sha256:)?([0-9a-f]{64})")


def diagnostic(stage, reasons, *, complete=False, digests=()):
    if stage not in ("qualification", "variant", "grading", "comparison"):
        raise ValueError("unknown stage")
    observed = set()
    for raw in reasons:
        code = raw if isinstance(raw, str) else ""
        if stage == "qualification" and code not in KNOWN:
            phase, _, suffix = code.partition("_")
            if phase in ("base", "overlay", "fixed") and suffix in ("timeout", "resource", "infrastructure", "unknown_runner_status"):
                code = suffix
        observed.add(code if code in KNOWN else "unrecognized_state")
    if not observed and not complete:
        observed.add("unrecognized_state")
    ordered = [(state, code) for state, group in CATEGORIES for code in sorted(group & observed)]
    state, primary = ordered[0] if ordered else ("complete", "completed")
    refs = set()
    for value in digests:
        match = HEX.fullmatch(value) if isinstance(value, str) else None
        if match:
            refs.add("sha256:" + match[1])
    return {"schema_version": 1, "stage": stage, "state": state, "primary": primary,
            "secondary": [code for _, code in ordered[1:]], "evidence_digests": sorted(refs)}


def qualification(result):
    attestation = result.get("attestation") or {}
    return diagnostic("qualification", result.get("reasons", ()), complete=result.get("qualified") is True,
                      digests=[attestation.get("manifest_digest")])


def variant(row, limitation):
    reasons = [limitation] if limitation else []
    if any(p["result"] == "fail" for p in row["probes"]):
        reasons.append("visible_probe_failed")
    return diagnostic("variant", reasons, complete=row["state"] == "measured", digests=[row["variant_digest"]])


def grading(receipt):
    reason = receipt.get("reason")
    return diagnostic("grading", [reason] if reason else [], complete=receipt.get("verdict") == "resolved",
                      digests=[receipt.get("manifest_digest"), receipt.get("patch_digest")])
