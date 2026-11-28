"""Select a tested whole-file subset of one frozen Python draft using public probes only."""

import argparse
import hashlib
import itertools
import json
import re
import os
import shutil
import tempfile
from pathlib import Path, PurePosixPath

from services.common import digest, git
from services.worker import diagnostics
from services.worker.layouts import PYTEST
from services.worker.runners import DockerRunner
from services.worker.workspace import MAX_PATCH_BYTES, InvalidPatch, checkout, stage_candidate, write_files


RULE = "whole-files-v1:max-restored:min-lines:group-ids"
REF = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}")


def content_digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def groups(repo, base, patch):
    with tempfile.TemporaryDirectory() as tree:
        checkout(repo, base, tree)
        paths, stripped = stage_candidate(tree, patch, PYTEST)
        if stripped:
            raise InvalidPatch("test_edit")
        if len(paths) > 3:
            raise InvalidPatch("group_limit")
        result = {}
        for index, path in enumerate(sorted(paths)):
            args = ("--cached", "--no-renames", "HEAD", "--", f":(literal){path}")
            part = git(tree, "diff", *args).decode()
            added, removed, _ = git(tree, "diff", "--numstat", *args).split(b"\t", 2)
            lines = int(added) + int(removed)
            if not lines:
                raise InvalidPatch("non_textual_group")
            result[f"g{index + 1}"] = (part, lines)
        return result


def frozen_suite(suite):
    if not isinstance(suite, dict):
        raise InvalidPatch("unverified_suite")
    probes, files = suite.get("probes"), suite.get("files")
    if (suite.get("eligible") is not True or not isinstance(probes, list) or not probes
            or not isinstance(files, dict) or digest({"probes": probes, "files": files}) != suite.get("suite_digest")):
        raise InvalidPatch("unverified_suite")
    for path, value in files.items():
        parts = PurePosixPath(path).parts
        if not parts or parts[0] != "probes" or len(parts) < 2 or ".." in parts or not isinstance(value, str):
            raise InvalidPatch("invalid_visible_file")
    for p in probes:
        if (not isinstance(p, dict) or not isinstance(p.get("id"), str) or not REF.fullmatch(p["id"])
                or not isinstance(p.get("node_id"), str) or not p["node_id"] or not p.get("source")
                or p.get("kind") not in ("preservation", "reproduction")):
            raise InvalidPatch("invalid_probe")
    if (len({p["id"] for p in probes}) != len(probes)
            or len({p["node_id"] for p in probes}) != len(probes)
            or {p["kind"] for p in probes} != {"preservation", "reproduction"}):
        raise InvalidPatch("invalid_probe_suite")
    return sorted(probes, key=lambda p: p["id"]), files


def measure(repo, base, patch, runner, probes, files):
    observations = []
    tree_digest = None
    for _ in range(2):
        with tempfile.TemporaryDirectory() as tree:
            checkout(repo, base, tree)
            _, stripped = stage_candidate(tree, patch, PYTEST)
            if stripped:
                raise InvalidPatch("test_edit")
            tree_digest = content_digest(git(tree, "write-tree").strip())
            # Never pass the intermediate Git index or history to the test process.
            shutil.rmtree(Path(tree) / ".git")
            write_files(tree, files)
            run = runner(tree, ["tests", "probes"] if files else ["tests"])
            if run.status != "ok":
                state = "invalid" if run.status == "collection_error" else "unavailable"
                reason = run.status if run.status in ("collection_error", "timeout", "resource", "infrastructure") else "unknown_runner_status"
                return tree_digest, state, [], reason
            observations.append([run.results.get(p["node_id"]) for p in probes])
    pairs = zip(probes, *observations)
    outcomes = [{"probe_id": p["id"], "result": ("flaky" if a != b else
                 {"passed": "pass", "failed": "fail"}.get(a, "unavailable"))} for p, a, b in pairs]
    state = "measured" if all(o["result"] in ("pass", "fail") for o in outcomes) else "unavailable"
    uncertain = {o["result"] for o in outcomes}
    reason = "flaky_probe" if "flaky" in uncertain else "missing_probe" if "unavailable" in uncertain else None
    return tree_digest, state, outcomes, reason


def explore(repo, base, draft, suite, runner, *, checkpoint, max_variants=8):
    """Emit public v1 identities and vectors plus the selected net patch for the private caller."""
    checkpoint_id = checkpoint["checkpoint_id"]
    if not REF.fullmatch(checkpoint_id) or not 0 <= max_variants <= 8:
        raise ValueError("invalid checkpoint or variant bound")
    base = git(repo, "rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}").decode().strip()
    base_digest = content_digest(git(repo, "rev-parse", f"{base}^{{tree}}").strip())
    variants, parts, choices = [], {}, []
    limitations = {}
    result = {"status": "abstained", "reason": "ineligible"}
    detail = None
    try:
        probes, files = frozen_suite(suite)
        if len(draft.encode()) > MAX_PATCH_BYTES:
            raise InvalidPatch("patch_too_large")
        expected = {"base_digest": base_digest, "draft_digest": content_digest(draft.encode()),
                    "image_digest": runner.image.split("@")[-1],
                    "probe_suite_digest": "sha256:" + suite["suite_digest"],
                    "grouping_version": "whole-files-v1", "bounds_version": "groups3-repeats2-v1"}
        if any(checkpoint.get(key) != value for key, value in expected.items()):
            raise InvalidPatch("checkpoint_mismatch")
        parts = groups(repo, base, draft)
        subsets = [combo for size in range(len(parts) + 1) for combo in itertools.combinations(parts, size)]
        for combo in subsets:
            patch = "".join(parts[g][0] for g in combo)
            identity = {"schema_version": 1, "checkpoint_id": checkpoint_id, "base_digest": base_digest,
                        "group_ids": list(combo), "patch_digest": content_digest(patch.encode())}
            state, tree, outcomes, reason = "untested", None, [], "variant_limit"
            if len(variants) < max_variants:
                try:
                    tree, state, outcomes, reason = measure(repo, base, patch, runner, probes, files)
                except InvalidPatch as exc:
                    state, reason = "invalid", exc.reason
            row = {"schema_version": 1, "identity": identity, "variant_digest": "sha256:" + digest(identity),
                   "checkout_digest": tree, "state": state, "probes": outcomes, "artifact_ref": None, "elapsed_ms": None}
            if reason:
                limitations[row["variant_digest"]] = reason
            variants.append(row)
            if state == "measured":
                vector = {o["probe_id"]: o["result"] for o in outcomes}
                keeps = all(vector[p["id"]] == "pass" for p in probes if p["kind"] == "preservation")
                restored = sum(vector[p["id"]] == "pass" for p in probes if p["kind"] == "reproduction")
                if not combo and (not keeps or restored):
                    detail = "baseline_mismatch"
                if combo and keeps and restored:
                    choices.append((-restored, sum(parts[g][1] for g in combo), combo, row))
        if any(v["state"] != "measured" for v in variants):
            result["reason"] = "incomplete"
        elif not detail:
            if not choices:
                result["reason"] = "no_improvement"
            else:
                negative_score, lines, chosen, row = min(choices)
                if len(chosen) == len(parts):
                    result["reason"] = "full_only"
                elif row["checkout_digest"] == variants[-1]["checkout_digest"]:
                    result["reason"] = "equivalent"
                else:
                    result = {"status": "selected", "variant_digest": row["variant_digest"],
                              "restored_probes": -negative_score, "changed_lines": lines}
    except (InvalidPatch, UnicodeDecodeError) as exc:
        detail = exc.reason if isinstance(exc, InvalidPatch) else "unsupported_encoding"
    selection = {"schema_version": 1, "checkpoint_id": checkpoint_id, "probe_matrix_digest": "sha256:" + digest(variants),
                 "rule_digest": content_digest(RULE.encode()), "tested_variants": sum(v["state"] == "measured" for v in variants),
                 "scheduled_variants": max(1, len(variants)), "result": result}
    selected_patch = "".join(parts[g][0] for g in chosen) if result["status"] == "selected" else None
    observations = [diagnostics.variant(row, limitations.get(row["variant_digest"])) for row in variants]
    return {"diagnostics": observations, "variants": variants, "selection": selection, "detail": detail, "limitations": limitations, "selected_patch": selected_patch}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("repo", "base", "checkpoint", "draft", "suite"):
        parser.add_argument(key)
    parser.add_argument("--image", required=True)
    parser.add_argument("--selected-out", help="new private file for the selected net patch")
    args = parser.parse_args()
    result = explore(args.repo, args.base, Path(args.draft).read_text(), json.loads(Path(args.suite).read_text()),
                     DockerRunner(args.image, PYTEST, timeout=90), checkpoint=json.loads(Path(args.checkpoint).read_text()))
    patch = result.pop("selected_patch")
    if args.selected_out and patch is not None:
        with os.fdopen(os.open(args.selected_out, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w") as target:
            target.write(patch)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
