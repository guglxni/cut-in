"""Assemble a shareable evidence package, only from approved files (CI-28).

Spec (JSON):
  {"approval": {"by", "scope"}, "pins": {"cut_in_commit", "nasiko_commit", "corpus_digest"},
   "license": "...", "files": [repo-relative paths], "reproduce": [commands],
   "claims": [{"id", "feature", "cohort", "status": "verified"|"unverified", "evidence": [paths],
               "note"}]}
Nothing is published or uploaded.
"""

import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path

from services.control.codex import SECRETS

PINS = ("cut_in_commit", "nasiko_commit", "corpus_digest")
COHORTS = ("coding", "handoff", "text_a2a", "tooling")
PRIVATE = re.compile(
    r"(^|/)(private|grader|hidden|sessions?)(/|$)|\.(db|sqlite3?|jsonl|pem|key|env)$|(^|/)\.env")


def problems(spec, root):
    root, found = Path(root).resolve(), []
    approval = spec.get("approval") or {}
    if not (approval.get("by") and approval.get("scope")):
        found.append("not_approved")
    pins = spec.get("pins") or {}
    found += [f"missing_pin:{key}" for key in PINS if not pins.get(key)]
    for key in ("license", "files", "reproduce", "claims"):
        if not spec.get(key):
            found.append(f"missing_{key}")
    files = spec.get("files") or []
    for name in files:
        path = (root / name).resolve()
        if (Path(name).is_absolute() or ".." in Path(name).parts or name != Path(name).as_posix()
                or path != root / name or name in ("MANIFEST.json", "README.md")):
            found.append(f"outside_repository:{name}")
        elif PRIVATE.search(name):
            found.append(f"private_path:{name}")
        elif not path.is_file():
            found.append(f"missing_file:{name}")
        else:
            # report the file only; echoing the match would leak it again
            if SECRETS.search(path.read_text(errors="replace")):
                found.append(f"possible_secret:{name}")
    for claim in spec.get("claims") or []:
        label = claim.get("id", "?")
        if claim.get("cohort") not in COHORTS:
            found.append(f"unknown_cohort:{label}")
        if claim.get("status") not in ("verified", "unverified"):
            found.append(f"unknown_status:{label}")
        evidence = claim.get("evidence") or []
        if claim.get("status") == "verified" and (not evidence or not set(evidence) <= set(files)):
            found.append(f"verified_without_packaged_evidence:{label}")
        if claim.get("status") == "unverified" and not claim.get("note"):
            found.append(f"unverified_without_reason:{label}")
    return found


def build(spec, root, destination):
    found = problems(spec, root)
    if found:
        raise ValueError(", ".join(found))
    destination = Path(destination)
    destination.mkdir(parents=True)
    hashes = {}
    for name in spec["files"]:
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(Path(root) / name, target)
        hashes[name] = hashlib.sha256(target.read_bytes()).hexdigest()
    manifest = {**spec, "files": hashes}
    (destination / "MANIFEST.json").write_text(json.dumps(manifest, indent=2, sort_keys=True))
    lines = ["# Evidence package", "", f"Approved by {spec['approval']['by']}: {spec['approval']['scope']}",
             "", "| Claim | Cohort | Status | Note |", "| --- | --- | --- | --- |"]
    lines += [f"| {c['feature']} | {c['cohort']} | {c['status']} | {c.get('note', '')} |"
              for c in spec["claims"]]
    lines += ["", "## Reproduce", "", "```bash", *spec["reproduce"], "```"]
    (destination / "README.md").write_text("\n".join(lines) + "\n")
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build a local evidence package.")
    parser.add_argument("spec")
    parser.add_argument("destination")
    parser.add_argument("--root", default=".")
    args = parser.parse_args(argv)
    try:
        build(json.loads(Path(args.spec).read_text()), args.root, args.destination)
    except ValueError as error:
        print(f"refused: {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
