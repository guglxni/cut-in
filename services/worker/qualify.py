"""Qualify one pytest layout, with hidden checks and visible probes kept apart (CI-18).

Supported: one project at the repository root (`pyproject.toml` or `setup.py`), a lock file,
and `tests/` as the only pytest root. Dependencies live in the runner image.

Gates, each repeated in fresh checkouts: base (old tests), base with the hidden overlay, fixed.
Native task acceptance does not depend on the probes; probes only decide handoff eligibility.
"""

import argparse
import json
import os
from pathlib import PurePosixPath
import tempfile
import tomllib

from services.common import digest, git
from services.worker import diagnostics
from services.worker.layouts import LAYOUTS, PYTEST
from services.worker.runners import DockerRunner, Run
from services.worker.workspace import InvalidPatch, checkout, overlay_between, write_files

LOCKS = ("uv.lock", "poetry.lock", "requirements.txt", "requirements-dev.txt")


def layout_reasons(repo, revision):
    names = set(git(repo, "ls-tree", "--name-only", revision).decode().split())
    reasons = []
    if not names & {"pyproject.toml", "setup.py"}:
        reasons.append("no_project_file")
    if "tests" not in names:
        reasons.append("no_tests_directory")
    if not names & set(LOCKS):
        reasons.append("unlocked_dependencies")
    if "pyproject.toml" in names:
        try:
            config = tomllib.loads(git(repo, "show", f"{revision}:pyproject.toml").decode())
            roots = config.get("tool", {}).get("pytest", {}).get("ini_options", {}).get("testpaths")
        except (ValueError, UnicodeDecodeError):
            return reasons + ["unreadable_project_file"]
        if roots and [r.rstrip("/") for r in ([roots] if isinstance(roots, str) else roots)] != ["tests"]:
            reasons.append("unsupported_test_roots")
    return reasons


def node_layout_reasons(repo, revision):
    names = set(git(repo, "ls-tree", "--name-only", revision).decode().split())
    reasons = []
    if "tests" not in names:
        reasons.append("no_tests_directory")
    if "package-lock.json" not in names:
        reasons.append("unlocked_dependencies")
    if "package.json" not in names:
        return reasons + ["no_project_file"]
    try:
        package = json.loads(git(repo, "show", f"{revision}:package.json").decode())
        script = package.get("scripts", {}).get("test", "")
        if package.get("workspaces"):
            reasons.append("unsupported_workspaces")
        if not isinstance(script, str) or script.strip().split()[:2] != ["node", "--test"]:
            reasons.append("unsupported_test_runner")
    except (ValueError, UnicodeDecodeError, AttributeError):
        reasons.append("unreadable_project_file")
    return reasons


LAYOUT_CHECKS = {"pytest": layout_reasons, "npm-node-test": node_layout_reasons}


def gate(repo, revision, files, runner, runs, paths=None):
    """Repeat in fresh checkouts. Returns (stable {id: status}, flaky ids, run statuses)."""
    observed = []
    for _ in range(runs):
        with tempfile.TemporaryDirectory() as tree:
            checkout(repo, revision, tree)
            write_files(tree, files)
            observed.append(runner(tree, paths) if paths else runner(tree))
    names = set().union(*(run.results for run in observed))
    flaky = {n for n in names if len({run.results.get(n) for run in observed}) > 1}
    stable = {n: observed[0].results[n] for n in names - flaky if n in observed[0].results}
    return stable, flaky, sorted({run.status for run in observed})


def qualify(repo, base, fix, runner, probes=(), runs=3, layout=PYTEST):
    if runs < 2:
        raise ValueError("stability needs at least two runs")
    base = git(repo, "rev-parse", f"{base}^{{commit}}").decode().strip()
    fix = git(repo, "rev-parse", f"{fix}^{{commit}}").decode().strip()

    def rejected(*reasons, **extra):
        return {"qualified": False, "reasons": list(reasons), **extra}

    problems = LAYOUT_CHECKS[layout.name](repo, base)
    if problems:
        return rejected(*problems)
    try:
        overlay = overlay_between(repo, base, fix, layout)
    except InvalidPatch as error:
        return rejected(error.reason)
    if not any(content is not None for content in overlay.values()):
        return rejected("no_test_change")
    changed = git(repo, "diff", "--name-only", "--no-renames", base, fix).decode().split()
    if not any(not layout.is_test(p) for p in changed):
        return rejected("no_code_change")

    old, old_flaky, old_status = gate(repo, base, {}, runner, runs)
    before, before_flaky, before_status = gate(repo, base, overlay, runner, runs)
    after, after_flaky, after_status = gate(repo, fix, {}, runner, runs)
    for name, statuses in (("base", old_status), ("overlay", before_status), ("fixed", after_status)):
        if any(s not in ("ok", "collection_error", "timeout", "resource", "infrastructure") for s in statuses):
            return rejected(f"{name}_unknown_runner_status")
        broken = [s for s in statuses if s in ("timeout", "resource", "infrastructure")]
        if broken:
            return rejected(f"{name}_{broken[0]}")
    if "collection_error" in after_status:
        return rejected("fixed_collection_error")
    if any(status == "failed" for status in after.values()):
        return rejected("fixed_checks_failed")

    flaky = sorted(old_flaky | before_flaky | after_flaky)
    passing = {n for n, status in after.items() if status == "passed"} - set(flaky)
    fail_to_pass = sorted(n for n in passing if before.get(n) == "failed" or
                          (n not in before and "collection_error" in before_status))
    pass_to_pass = sorted(n for n in passing if old.get(n) == before.get(n) == "passed")
    if not fail_to_pass:
        return rejected(*(["flaky"] if flaky else ["no_fail_to_pass"]), flaky=flaky)

    warnings = []
    if "collection_error" in before_status and not any(before.get(n) == "failed" for n in fail_to_pass):
        # often a test importing a name only this fix introduces; a reviewer should look
        warnings.append("regression_signal_is_collection_only")

    manifest = {"base": base, "layout": layout.name, "overlay": overlay, "runs": 2,
                "mandatory": fail_to_pass + pass_to_pass}
    return {
        "qualified": True, "reasons": [], "warnings": warnings,
        "private": {"manifest": manifest, "fix": fix, "FAIL_TO_PASS": fail_to_pass,
                    "PASS_TO_PASS": pass_to_pass, "flaky": flaky},
        "attestation": {"base": base, "runs": runs, "isolation": runner.isolation,
                        "manifest_digest": digest(manifest), "fail_to_pass": len(fail_to_pass),
                        "pass_to_pass": len(pass_to_pass), "flaky": len(flaky)},
        "probe_suite": probe_suite(repo, base, probes, overlay, fail_to_pass, old, old_flaky,
                                   runner, runs),
    }


def probe_suite(repo, base, probes, overlay, fail_to_pass, old, old_flaky, runner, runs):
    """Visible probes: {id, kind, source, node_id, files {probes/…: text}}. `preexisting_test`
    probes name a base test and carry no files."""
    reasons = []
    files = {}
    hidden_text = {digest(text) for text in overlay.values() if text is not None}
    if len({p["id"] for p in probes}) != len(probes) or len({p["node_id"] for p in probes}) != len(probes):
        return {"eligible": False, "reasons": ["duplicate_probe"]}
    for probe in probes:
        own = probe.get("files") or {}
        if probe["kind"] not in ("reproduction", "preservation") or not probe.get("source"):
            reasons.append(f"{probe['id']}:invalid_probe")
        elif any(name in files and files[name] != content for name, content in own.items()):
            reasons.append(f"{probe['id']}:conflicting_probe_files")
        elif any(not path.startswith("probes/") or ".." in PurePosixPath(path).parts for path in own):
            reasons.append(f"{probe['id']}:probe_outside_probes_directory")
        elif probe["node_id"] in fail_to_pass or any(digest(t) in hidden_text for t in own.values()):
            reasons.append(f"{probe['id']}:probe_overlaps_hidden")
        else:
            files.update(own)
    if reasons or not probes:
        return {"eligible": False, "reasons": reasons or ["no_probes"]}

    added, added_flaky, statuses = (gate(repo, base, files, runner, runs, ["probes"])
                             if files else ({}, set(), []))
    if any(status != "ok" for status in statuses):
        reasons.append("incomplete_probe_run")
    results = {**old, **added}
    for probe in probes:
        node, wanted = probe["node_id"], "failed" if probe["kind"] == "reproduction" else "passed"
        if node in old_flaky | added_flaky:
            reasons.append(f"{probe['id']}:flaky_probe")
        elif results.get(node) != wanted:
            reasons.append(f"{probe['id']}:base_outcome_not_{wanted}")
    for kind in ("reproduction", "preservation"):
        if not any(p["kind"] == kind for p in probes):
            reasons.append(f"no_{kind}_probe")
    suite = {"probes": [{k: p[k] for k in ("id", "kind", "source", "node_id")} for p in probes],
             "files": files}
    return {"eligible": not reasons, "reasons": reasons, **suite, "suite_digest": digest(suite)}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Qualify one base/fix pair in a container.")
    parser.add_argument("repo")
    parser.add_argument("base")
    parser.add_argument("fix")
    parser.add_argument("--image", required=True, help="digest-pinned, with the test runner and dependencies")
    parser.add_argument("--layout", default="pytest", choices=sorted(LAYOUTS))
    parser.add_argument("--probes", help="JSON list of probe definitions")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--private-out", required=True, help="grader manifest; keep out of git")
    args = parser.parse_args(argv)
    probes = json.load(open(args.probes)) if args.probes else []
    layout = LAYOUTS[args.layout]
    result = qualify(args.repo, args.base, args.fix, DockerRunner(args.image, layout),
                     probes, args.runs, layout)
    with os.fdopen(os.open(args.private_out, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w") as handle:
        json.dump(result.pop("private", {}), handle)
    result["diagnostic"] = diagnostics.qualification(result)
    print(json.dumps(result, indent=2))
    return 0 if result["qualified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
