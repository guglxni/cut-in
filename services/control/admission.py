"""Admit real Python repairs and record handoff eligibility (CI-05).

Reads git history only; nothing from the source repository is executed. The public task record
never carries the fix commit, its diff or its test paths.

Supported: single project at the repository root, tests under `tests/`. The mainline is walked;
a merged pull request counts as its diff against the first parent.
"""

import argparse
import json
import os
import fcntl
import re
from pathlib import Path

from services.common import digest, git

SCHEMA_VERSION = 1
HARNESS = re.compile(
    r"(^|/)(conftest\.py|pytest\.ini|tox\.ini|setup\.py|setup\.cfg|pyproject\.toml|uv\.lock|"
    r"poetry\.lock|requirements[^/]*\.(txt|in))$")
PROBE_KINDS = ("reproduction", "preservation")
PROBE_SOURCES = ("issue", "preexisting_test")


def classify(repo, sha):
    """Screen one commit. Returns a candidate dict with `reasons` (empty means usable)."""
    sha = git(repo, "rev-parse", f"{sha}^{{commit}}").decode().strip()
    parents = git(repo, "rev-list", "--parents", "-n", "1", sha).decode().split()[1:]
    candidate = {"fix": sha, "base": parents[0] if parents else None, "reasons": []}
    if not parents:
        candidate["reasons"] = ["no_parent"]
        return candidate
    changed = git(repo, "diff", "--name-only", "--no-renames", "-z", parents[0], sha).decode()
    paths = [path for path in changed.split("\0") if path]
    tests = [p for p in paths if p.startswith("tests/")]
    harness = [p for p in paths if HARNESS.search(p)]
    code = [p for p in paths if p.endswith(".py") and p not in tests and p not in harness]
    if not git(repo, "ls-tree", "-d", "--name-only", sha, "tests"):
        candidate["reasons"].append("unsupported_layout")
    if not any(p.endswith(".py") for p in tests):
        candidate["reasons"].append("no_test_change")
    if not code:
        candidate["reasons"].append("no_python_code_change")
    if harness:
        candidate["reasons"].append("harness_change")
    candidate.update(code_paths=code, test_paths=tests)
    if not candidate["reasons"]:
        # patch-id ignores line numbers and commit metadata, so re-landed fixes collapse together
        diff = git(repo, "diff", parents[0], sha, "--", *code, *tests)
        candidate["fingerprint"] = git(repo, "patch-id", "--stable", stdin=diff).decode().split()[0]
    return candidate


def scan(repo, revision="HEAD", limit=200):
    shas = git(repo, "rev-list", "--first-parent", f"--max-count={limit}", revision).decode().split()
    candidates = [classify(repo, sha) for sha in shas]
    rejected = {}
    for candidate in candidates:
        for reason in candidate["reasons"]:
            rejected[reason] = rejected.get(reason, 0) + 1
    usable = [c for c in candidates if not c["reasons"]]
    unique = {c["fingerprint"] for c in usable}
    return {"scanned": len(candidates), "screened_in": len(usable),
            "duplicate_patches": len(usable) - len(unique),
            "rejected_by_reason": dict(sorted(rejected.items())), "candidates": usable}


class Corpus:
    """Append-only funnel. `private/` holds fix lineage and is owner-only."""

    def __init__(self, root):
        self.root = Path(root)
        (self.root / "public").mkdir(parents=True, exist_ok=True)
        (self.root / "private").mkdir(exist_ok=True, mode=0o700)
        (self.root / "private").chmod(0o700)
        self.ledger = self.root / "funnel.jsonl"

    def entries(self):
        if not self.ledger.exists():
            return []
        return [json.loads(line) for line in self.ledger.read_text().splitlines()]

    def _log(self, entry):
        fd = os.open(self.ledger, os.O_CREAT | os.O_APPEND | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, "a") as handle:
            os.fchmod(fd, 0o600)
            handle.write(json.dumps(entry, sort_keys=True) + "\n")
        return entry

    def admit(self, repo, repository, fix, decision):
        """`decision` is the human reviewer's: rights, issue, ruling, probes, optional session."""
        with (self.root / "private" / ".admission.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            return self._admit(repo, repository, fix, decision)

    def _admit(self, repo, repository, fix, decision):
        candidate = classify(repo, fix)
        reasons = list(candidate["reasons"])
        rights = decision.get("rights") or {}
        issue = decision.get("issue") or {}
        if rights.get("decision") != "permitted" or not rights.get("basis"):
            reasons.append("missing_rights")
        if not issue.get("locator") or not issue.get("prompt"):
            reasons.append("missing_issue")
        if not decision.get("reviewer"):
            reasons.append("unreviewed")
        if decision.get("ruling") != "admit":
            reasons.append("ambiguous" if decision.get("ruling") == "ambiguous" else "not_admitted")
        if decision.get("session") and decision["session"].get("consent") is not True:
            reasons.append("session_without_consent")

        source_id = "src_" + digest([repository, candidate["base"], candidate["fix"]])[:16]
        entry = {"source_id": source_id, "repository": repository, "fix": candidate["fix"],
                 "cluster_id": candidate.get("fingerprint"),
                 "kind": "session_backed" if decision.get("session") else "public_history"}
        if reasons:
            return self._log({**entry, "disposition": "rejected", "reasons": reasons})
        if any(e["disposition"] == "admitted" and e["cluster_id"] == entry["cluster_id"]
               for e in self.entries()):
            return self._log({**entry, "disposition": "duplicate", "reasons": ["duplicate_patch"]})

        probes = [{k: p[k] for k in ("kind", "source", "description")}
                  for p in decision.get("probes", [])
                  if p.get("kind") in PROBE_KINDS and p.get("source") in PROBE_SOURCES
                  and isinstance(p.get("description"), str) and p["description"].strip()]
        missing = [k for k in PROBE_KINDS if k not in {p["kind"] for p in probes}]
        handoff = [f"no_{kind}_probe" for kind in missing]

        public = {"schema_version": SCHEMA_VERSION, "source_id": source_id,
                  "repository": repository, "base": candidate["base"], "language": "python",
                  "adapter": "pytest", "prompt": issue["prompt"], "probes": probes}
        public["task_digest"] = digest(public)
        private = {"source_id": source_id, "fix": candidate["fix"], "base": candidate["base"],
                   "code_paths": candidate["code_paths"], "test_paths": candidate["test_paths"],
                   "fingerprint": candidate["fingerprint"], "rights": rights,
                   "issue_locator": issue["locator"], "reviewer": decision["reviewer"]}
        hidden = self.root / "private" / f"{source_id}.json"
        hidden.touch(mode=0o600)
        hidden.write_text(json.dumps(private, sort_keys=True))
        (self.root / "public" / f"{source_id}.json").write_text(json.dumps(public, sort_keys=True))
        return self._log({**entry, "disposition": "admitted", "reasons": [],
                          "probes_documented": not missing, "handoff_reasons": handoff,
                          "task_digest": public["task_digest"]})

    def funnel(self):
        """Later stages are filled by qualification and run records, not by intake."""
        entries = self.entries()
        admitted = [e for e in entries if e["disposition"] == "admitted"]
        return {
            "decided": len(entries),
            "admitted": len(admitted),
            "rejected": sum(e["disposition"] == "rejected" for e in entries),
            "duplicate": sum(e["disposition"] == "duplicate" for e in entries),
            "probes_documented": sum(e["probes_documented"] for e in admitted),
            "by_kind": {k: sum(e["kind"] == k for e in admitted)
                        for k in ("public_history", "session_backed")},
        }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Screen git history without executing it.")
    parser.add_argument("repo")
    parser.add_argument("--revision", default="HEAD")
    parser.add_argument("--limit", type=int, default=200)
    args = parser.parse_args(argv)
    print(json.dumps(scan(args.repo, args.revision, args.limit), indent=2))


if __name__ == "__main__":
    main()
