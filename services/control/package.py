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
import os
import re
import stat
from contextlib import ExitStack
import shutil
from pathlib import Path

from services.control.codex import SECRETS

PINS = ("cut_in_commit", "nasiko_commit", "corpus_digest")
COHORTS = ("coding", "handoff", "text_a2a", "tooling")
PRIVATE = re.compile(
    r"(^|/)(private|grader|hidden|hidden-grading|sessions?|\.git)(/|$)|"
    r"\.(db|sqlite3?)(-(wal|shm|journal))?$|\.(jsonl|pem|key|env)$|(^|/)\.env", re.I)


def read_regular(root, name):
    """Open each path component beneath the approved directory without following links."""
    with ExitStack() as stack:
        directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        parent = os.open(root, directory_flags)
        stack.callback(os.close, parent)
        parts = Path(name).parts
        for part in parts[:-1]:
            parent = os.open(part, directory_flags, dir_fd=parent)
            stack.callback(os.close, parent)
        fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError("not_a_regular_file")
            return stream.read()


def inspect_package(spec, root):
    root, found, contents = Path(root).resolve(), [], {}
    if SECRETS.search(json.dumps(spec, ensure_ascii=False)):
        return ["possible_secret:package_metadata"], {}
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
        if (not isinstance(name, str) or not Path(name).parts or Path(name).is_absolute()
                or ".." in Path(name).parts or name != Path(name).as_posix()
                or Path(name).parts[0].lower() in ("manifest.json", "readme.md")):
            found.append(f"outside_repository:{name}")
        elif PRIVATE.search(name):
            found.append(f"private_path:{name}")
        elif name in contents:
            found.append(f"duplicate_path:{name}")
        else:
            try:
                data = read_regular(root, name)
            except (OSError, ValueError):
                found.append(f"missing_file:{name}")
                continue
            if SECRETS.search(data.decode("utf-8", errors="replace")):
                found.append(f"possible_secret:{name}")
            else:
                contents[name] = data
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
    return found, contents


def problems(spec, root):
    return inspect_package(spec, root)[0]


def build(spec, root, destination):
    found, contents = inspect_package(spec, root)
    if found:
        raise ValueError(", ".join(found))
    destination = Path(destination)
    destination.mkdir(parents=True, mode=0o700)
    try:
        return write_package(spec, contents, destination)
    except BaseException:
        shutil.rmtree(destination)
        raise


def write_package(spec, contents, destination):
    hashes = {}
    for name, data in contents.items():
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        hashes[name] = hashlib.sha256(data).hexdigest()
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
