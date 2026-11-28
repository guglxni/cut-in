"""Run and record the pinned native Nasiko baseline through its documented CLI (CI-17).

Needs an approved workspace with evals enabled, GitHub access, a batch runtime and two priced LLM
configs. Native evals take Claude Code sessions on Cargo repositories only. Outputs are kept as
captured, hashed and not interpreted: a reviewer checks qualification, prices and the observed
models in them and in the Router ledger.
"""

import argparse
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

NASIKO_COMMIT = "f9ad869d9940d1dd9fbf225612186bcc5df066e9"


def steps(args):
    """(name, argv) pairs. Step 1 builds a dataset; step 2 replays and reports it."""
    if args.session:
        return [("harnesses", ["nasiko", "eval", "harnesses"]),
                ("sessions", ["nasiko", "eval", "sessions", "--harness", "claude", "--limit", "20"]),
                ("dataset", ["nasiko", "eval", "datasets", "create", "--session", args.session,
                             "--wait"])]
    if args.run:
        report = ["nasiko", "eval", "report", args.run, "--format"]
        return [("report-md", [*report, "md"]), ("report-json", [*report, "json"])]
    return [("tasks", ["nasiko", "eval", "tasks", args.dataset]),
            ("run", ["nasiko", "eval", "runs", "create", "--dataset", args.dataset,
                     "--model", args.reference, "--model", args.candidate, "--wait"])]


def capture(commands, out, runner=subprocess.run):
    """Run each command into a new owner-only directory; stop at the first failure."""
    out = Path(out)
    out.mkdir(parents=True, mode=0o700)
    manifest = {"nasiko_source_reviewed": NASIKO_COMMIT, "complete": False, "steps": [],
                "started_at": datetime.now(timezone.utc).isoformat()}
    for name, command in [("version", ["nasiko", "--version"]), *commands]:
        try:
            done = runner(command, capture_output=True, text=True, timeout=4 * 3600)
            code, text = done.returncode, done.stdout + done.stderr
        except (OSError, subprocess.TimeoutExpired) as error:
            code, text = None, type(error).__name__
        (out / f"{name}.log").write_text(text)
        manifest["steps"].append({"name": name, "command": command, "exit_code": code,
                                  "sha256": hashlib.sha256(text.encode()).hexdigest()})
        if code != 0:
            break
    else:
        manifest["complete"] = True
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2))
    return manifest


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True, help="new private directory outside git")
    stage = parser.add_mutually_exclusive_group(required=True)
    stage.add_argument("--session", help="build a dataset from this consented session")
    stage.add_argument("--dataset", help="replay this reviewed dataset on two models (paid)")
    stage.add_argument("--run", help="save the reports of this run")
    parser.add_argument("--reference", help="LLM config name")
    parser.add_argument("--candidate", help="LLM config name")
    args = parser.parse_args(argv)
    if args.dataset and (not args.reference or not args.candidate or args.reference == args.candidate):
        parser.error("--dataset needs two different configs: --reference and --candidate")
    return args


def main(argv=None):
    args = parse_args(argv)
    return 0 if capture(steps(args), args.out)["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
