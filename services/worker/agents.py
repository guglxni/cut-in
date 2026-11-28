"""Run Aider and OpenCode from equal inputs in the same sandbox (CI-21).

Same image, canonical base, prompt, model alias, wall limit and router-only network; each runner
gets a fresh workdir with one root commit and the final patch is taken against it, as pinned
Nasiko does. Grade the patches with `grading.grade`; price them from Router ledger rows.

The operator supplies a Docker network that reaches the Router and nothing else, a per-attempt
token in ROUTER_TOKEN and the router base URL (ending in /v1) in ROUTER_URL.
"""

import json
import re
import shlex
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

from services.common import digest, read_output
from services.worker.diagnostics import diagnostic
from decimal import Decimal, InvalidOperation
from services.worker.layouts import PYTEST
from services.worker.runners import DIGEST_PINNED
from services.worker.workspace import MAX_PATCH_BYTES, InvalidPatch, apply_candidate, checkout

SAVE_DIFF = ('git add -A && git diff --cached --binary '
             '"$(git rev-list --max-parents=0 HEAD | tail -n 1)" > /eval/out/raw.patch')

# Flags checked against aider 5dc9490 args.py; the OpenCode line follows Nasiko f9ad869 agent.rs.
AIDER = ("aider --model openai/router --weak-model openai/router --editor-model openai/router "
         "--message-file /eval/in/prompt.md --yes-always --no-auto-commits --no-gitignore "
         "--no-analytics --no-check-update --no-show-release-notes --no-show-model-warnings "
         "--no-detect-urls --no-suggest-shell-commands --no-auto-lint --no-auto-test "
         "--chat-history-file /tmp/chat.md --input-history-file /tmp/input.txt")
OPENCODE = ('opencode run --model eval/router --agent build --format json --auto --dir /testbed '
            '"$(cat /eval/in/prompt.md)"')

RUNNERS = {
    "aider": {"command": AIDER, "env": 'OPENAI_API_BASE="$ROUTER_URL" OPENAI_API_KEY="$ROUTER_TOKEN"',
              "step_limit": False},
    "opencode": {"command": OPENCODE, "env": "OPENCODE_CONFIG=/eval/in/opencode.json",
                 "step_limit": True},
}


def opencode_config(max_steps):
    return {"provider": {"eval": {
        "npm": "@ai-sdk/openai-compatible",
        "options": {"baseURL": "{env:ROUTER_URL}", "apiKey": "{env:ROUTER_TOKEN}"},
        "models": {"router": {"name": "router", "tool_call": True}}}},
        "model": "eval/router", "small_model": "eval/router",
        "agent": {"build": {"steps": max_steps}},
        "permission": {"edit": "allow", "bash": "allow", "webfetch": "deny", "websearch": "deny",
                       "external_directory": "deny", "task": "deny"},
        "autoupdate": False, "share": "disabled", "snapshot": False}


def script(runner, wall_seconds, workdir="/testbed", io="/eval"):
    """The initial patch, if any, is applied after the root commit and a failure stops the
    attempt, so it can never silently run from the clean base."""
    spec = RUNNERS[runner]
    text = f"""set -u
export HOME=/tmp/home; mkdir -p "$HOME"
cd /testbed
git init -q && git config user.name eval && git config user.email eval@invalid
git add -A -f && git commit -qm base --allow-empty
if [ -s /eval/in/initial.patch ]; then git apply --index /eval/in/initial.patch || exit 90; fi
{runner} --version > /eval/out/version 2>&1
{spec['env']} timeout --signal=TERM {int(wall_seconds)} {spec['command']} > /eval/out/agent.log 2>&1
echo $? > /eval/out/exit_code
{SAVE_DIFF}
"""
    return text.replace("/testbed", shlex.quote(workdir)).replace("/eval", io)


def docker_command(image, network, tree, io, name):
    if not DIGEST_PINNED.fullmatch(image):
        raise ValueError("image must be pinned by sha256 digest")
    if network in ("bridge", "host", "default", "none") or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", network):
        raise ValueError("network must be a dedicated router-only network")
    return ["docker", "run", "--rm", "--name", name, "--pull", "never", "--network", network,
            "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--memory", "6g",
            "--cpus", "4", "--pids-limit", "4096", "-e", "ROUTER_URL", "-e", "ROUTER_TOKEN",
            "-v", f"{tree}:/testbed", "-v", f"{io}/in:/eval/in:ro", "-v", f"{io}/out:/eval/out",
            image, "bash", "/eval/in/agent.sh"]


def launch_isolated(command, **kwargs):
    network = command[command.index("--network") + 1]
    info = subprocess.run(["docker", "network", "inspect", network,
                           "--format", "{{.Driver}} {{.Internal}} {{.Id}}"],
                          capture_output=True, text=True, check=True, timeout=10).stdout.split()
    if len(info) != 3 or info[:2] != ["bridge", "true"] or not re.fullmatch(r"[0-9a-f]{64}", info[2]):
        raise ValueError("a dedicated internal bridge to the Router proxy is required")
    command[command.index("--network") + 1] = info[2]
    return subprocess.run(command, **kwargs)


def run_agent(runner, repo, envelope, network, initial_patch="", launch=launch_isolated, layout=PYTEST):
    """`envelope` = {base, prompt, image, model_config, wall_seconds, max_steps}."""
    if initial_patch:
        # the inherited patch obeys the same policy as any candidate, before an agent sees it
        with tempfile.TemporaryDirectory() as check:
            checkout(repo, envelope["base"], check)
            if apply_candidate(check, initial_patch, layout):
                raise InvalidPatch("initial_patch_edits_tests")
    with tempfile.TemporaryDirectory() as scratch:
        tree, io = Path(scratch) / "tree", Path(scratch) / "io"
        for directory in (tree, io / "in", io / "out"):
            directory.mkdir(parents=True)
        checkout(repo, envelope["base"], tree)
        (io / "in/prompt.md").write_text(envelope["prompt"])
        (io / "in/initial.patch").write_text(initial_patch)
        (io / "in/opencode.json").write_text(json.dumps(opencode_config(envelope["max_steps"])))
        (io / "in/agent.sh").write_text(script(runner, envelope["wall_seconds"]))
        name = f"cutin-{uuid.uuid4().hex}"
        started = time.monotonic()
        try:
            launch(docker_command(envelope["image"], network, tree, io, name),
                   capture_output=True, timeout=envelope["wall_seconds"] + 120)
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "kill", name], capture_output=True)
        def read(file):
            data = read_output(io / "out" / file, MAX_PATCH_BYTES if file == "raw.patch" else 1024)
            if data is None:
                return None
            try:
                return data.decode()
            except UnicodeDecodeError:
                return None

        code, patch = read("exit_code"), read("raw.patch")
        return {
            "runner": runner, "envelope_digest": digest(envelope), "initial_digest": digest(initial_patch),
            "version": (read("version") or "").strip() or None,
            "exit_code": int(code) if code and code.strip().isdigit() else None,
            "patch": patch, "state": "captured" if patch is not None else "no_capture",
            "wall_seconds": round(time.monotonic() - started, 1),
            "step_limit_enforced": RUNNERS[runner]["step_limit"],
            "observed_model": None, "ledger": [],     # filled from Router rows, never from the runner
        }


def compare(attempts, receipts):
    """Same-model comparison. `receipts` maps runner -> grading receipt."""
    problems = []
    if len(attempts) != 2 or {a["runner"] for a in attempts} != set(RUNNERS):
        problems.append("incomplete_pair")
    if len({a["envelope_digest"] for a in attempts}) != 1:
        problems.append("different_inputs")
    if len({a["initial_digest"] for a in attempts}) != 1:
        problems.append("different_starting_state")
    if any(a["state"] != "captured" for a in attempts):
        problems.append("patch_not_captured")
    models = {a["observed_model"] for a in attempts}
    if None in models:
        problems.append("model_unobserved")
    elif len(models) != 1:
        problems.append("different_models")
    seen = set()

    def settled(row):
        key = row.get("id")
        try:
            amount = Decimal(row["usd"])
        except (InvalidOperation, KeyError, TypeError):
            return False
        if (not isinstance(key, str) or not key or key in seen or row.get("status") != "settled"
                or not isinstance(row["usd"], str) or not amount.is_finite() or amount < 0):
            return False
        seen.add(key)
        return True

    for attempt in attempts:
        if attempt["state"] == "captured":
            receipt = receipts.get(attempt["runner"], {})
            if (receipt.get("verdict") not in ("resolved", "unresolved") or attempt["patch"] is None
                    or receipt.get("patch_digest") != digest(attempt["patch"])):
                problems.append("missing_or_unbound_grade")
                break
    if any(not a["ledger"] or not all(settled(row) for row in a["ledger"]) for a in attempts):
        problems.append("missing_price")
    return {
        "comparable": not problems, "problems": problems,
        "diagnostic": diagnostic("comparison", problems, complete=not problems,
                                 digests=[a["envelope_digest"] for a in attempts]),
        "runner_differences": ["step limit enforced only by some runners"]
        if len({a["step_limit_enforced"] for a in attempts}) > 1 else [],
        "rows": [{"runner": a["runner"], "version": a["version"], "exit_code": a["exit_code"],
                  "verdict": receipts.get(a["runner"], {}).get("verdict", "unavailable"),
                  "ledger": a["ledger"]} for a in attempts],
    }
