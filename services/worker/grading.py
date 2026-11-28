"""Independent hidden grading of a final net patch against the canonical base (CI-06).

Manifest (private): {"base", "layout", "overlay": {path: text|None}, "mandatory": [test ids],
"runs": n}. The patch must be the complete diff from the base, inherited work included.

Verdicts: resolved | unresolved (a mandatory check failed) | invalid (the patch could not be
measured) | unavailable (the measurement itself failed or disagreed).
"""

import tempfile

from services.common import digest
from services.worker import diagnostics
from services.worker.layouts import LAYOUTS
from services.worker.workspace import InvalidPatch, apply_candidate, checkout, write_files


def grade(repo, manifest, patch, runner):
    layout = LAYOUTS[manifest["layout"]]
    receipt = {"base": manifest["base"], "manifest_digest": digest(manifest),
               "patch_digest": digest(patch), "isolation": runner.isolation, "runs": 0,
               "stripped_test_edits": 0, "private": {}}

    def done(verdict, reason="", **private):
        receipt.update(verdict=verdict, reason=reason, private=private)
        return receipt

    if not manifest["mandatory"] or manifest.get("runs", 1) < 1:
        return done("unavailable", "empty_manifest")
    observed = []
    for _ in range(manifest.get("runs", 1)):
        with tempfile.TemporaryDirectory() as tree:
            try:
                checkout(repo, manifest["base"], tree)
                receipt["stripped_test_edits"] = len(apply_candidate(tree, patch, layout))
            except InvalidPatch as error:
                return done("invalid", error.reason)
            write_files(tree, manifest["overlay"])
            run = runner(tree)
        receipt["runs"] += 1
        if run.status in ("timeout", "resource", "infrastructure"):
            return done("unavailable", run.status)
        if run.status not in ("ok", "collection_error"):
            return done("unavailable", "unknown_runner_status")
        observed.append((run.status, {name: run.results.get(name) for name in manifest["mandatory"]}))

    if any(item != observed[0] for item in observed):
        return done("unavailable", "unstable")
    status, results = observed[0]
    failed = [name for name, result in results.items() if result == "failed"]
    missing = [name for name, result in results.items() if result in (None, "skipped")]
    if status == "collection_error":
        return done("invalid", "collection_error", missing=missing)
    if failed:
        return done("unresolved", "assertions_failed", failed=failed, missing=missing)
    if missing or any(value != "passed" for value in results.values()):
        return done("invalid", "missing_ids", missing=missing)
    return done("resolved")


def public_receipt(receipt):
    """Safe to show a candidate or put in a report: no test ids, no overlay."""
    fields = ("base", "manifest_digest", "patch_digest", "isolation", "runs",
              "stripped_test_edits", "verdict", "reason")
    result = {key: receipt[key] for key in fields if key in receipt}
    result["diagnostic"] = diagnostics.grading(receipt)
    result["reason"] = result["diagnostic"]["primary"] if receipt.get("reason") else ""
    return result
