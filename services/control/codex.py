"""Import consented Codex sessions with exact source linkage (CI-19).

Format handled: Codex rollout JSONL (`session_meta` with `git`, `response_item` messages and
function or custom tool calls), edits as `apply_patch` envelopes. Anything else is reported as a
gap, never guessed. `dry_run` writes nothing. Output contains private prompts: keep it out of git.
"""

import argparse
import json
import re
from datetime import datetime, timedelta
from pathlib import Path

from services.common import digest, git

FORMAT_VERSION = "codex-rollout-1"
PATCH_FILE = re.compile(r"^\*\*\* (?:Add|Update|Delete) File: (.+?)\s*$|^\*\*\* Move to: (.+?)\s*$", re.M)
WINDOW = timedelta(hours=2)   # the window native Nasiko uses; do not widen without evidence
# shortcut: pattern redaction only; names and free-form private data need the human review.
SECRETS = re.compile(
    r"sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|Bearer\s+[A-Za-z0-9._-]{20,}|[\w.+-]+@[\w-]+\.[\w.]+")


def redact(text):
    return SECRETS.subn("[redacted]", text)


def repo_name(url):
    """host/owner/name from an https or ssh remote."""
    match = re.search(r"(?:@|//)(?:[^@/]*@)?([^/:]+)[:/](.+?)(?:\.git)?/?$", url or "")
    return f"{match[1]}/{match[2]}".lower() if match else None


def when(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def normalize(path):
    record = {"format": FORMAT_VERSION, "session_id": None, "cwd": None, "repo": None,
              "branch": None, "head_at_start": None, "started_at": None, "ended_at": None,
              "prompts": [], "edited_files": [], "redactions": 0, "gaps": []}
    files, calls, gaps = set(), 0, set()
    for line in Path(path).read_text(errors="replace").splitlines():
        try:
            row = json.loads(line)
            kind, payload = row["type"], row["payload"]
        except (ValueError, KeyError, TypeError):
            gaps.add("unreadable_line")
            continue
        record["ended_at"] = row.get("timestamp") or record["ended_at"]
        if not isinstance(payload, dict):
            continue
        if kind == "session_meta":
            info = payload.get("git") or {}
            record.update(session_id=payload.get("id"), cwd=payload.get("cwd"),
                          started_at=payload.get("timestamp"), branch=info.get("branch"),
                          head_at_start=info.get("commit_hash"),
                          repo=repo_name(info.get("repository_url")))
        elif kind == "response_item" and payload.get("type") == "message":
            if payload.get("role") != "user":
                continue
            text = "".join(p.get("text", "") for p in payload.get("content") or []).strip()
            if text and not text.startswith("<"):   # harness-injected context starts with a tag
                clean, count = redact(text)
                record["prompts"].append(clean)
                record["redactions"] += count
        elif payload.get("type") in ("function_call", "custom_tool_call"):
            calls += 1
            if payload.get("name", "").rsplit(".", 1)[-1] != "apply_patch":
                continue
            body = str(payload.get("input") or payload.get("arguments") or "").replace("\\n", "\n")
            for match in PATCH_FILE.finditer(body):
                name = match[1] or match[2]
                if record["cwd"] and name.startswith(record["cwd"].rstrip("/") + "/"):
                    name = name[len(record["cwd"].rstrip("/")) + 1:]
                files.add(name)
    if record["session_id"] is None:
        gaps.add("unknown_format")
    if calls and not files:
        gaps.add("no_recognized_edits")
    record.update(edited_files=sorted(files), gaps=sorted(gaps))
    return record


def missing(record):
    needed = {"session_id": "no_session_id", "started_at": "no_timestamps", "prompts": "no_prompt",
              "repo": "no_repository", "branch": "no_branch", "head_at_start": "no_start_commit",
              "edited_files": "no_edits"}
    return [reason for key, reason in needed.items() if not record[key]]


def link(record, repo_path):
    """linked: exactly one commit on the branch, in the window, descending from the session's
    start commit, explains the edits. review: partial or several. unlinked or ineligible else."""
    def out(status, reasons, commits=()):
        return {"status": status, "reasons": reasons, "commits": list(commits)}

    problems = missing(record)
    if problems:
        return out("ineligible", problems)
    origin = git(repo_path, "remote", "get-url", "origin", check=False).decode().strip()
    if repo_name(origin) != record["repo"]:
        return out("unlinked", ["wrong_repository"])
    start_commit = record["head_at_start"]
    if not re.fullmatch(r"[0-9a-f]{7,64}", start_commit):
        return out("unlinked", ["start_commit_unreadable"])
    branch = git(repo_path, "rev-parse", "--verify", "--quiet", "--end-of-options",
                 f"{record['branch']}^{{commit}}", check=False).decode().strip()
    if not branch:
        return out("unlinked", ["branch_not_found"])
    history = git(repo_path, "log", branch, "--no-merges", "--format=%H %P %cI", f"^{start_commit}",
                  check=False).decode()
    start = when(record["started_at"])
    end = when(record["ended_at"] or record["started_at"]) + WINDOW
    edited, matches = set(record["edited_files"]), []
    for line in history.splitlines():
        sha, *parents, date = line.split()
        if not parents or not start <= when(date) <= end:
            continue
        # A merged side branch can be reachable from HEAD without descending from the session.
        if git(repo_path, "merge-base", start_commit, sha, check=False).decode().strip() != git(
                repo_path, "rev-parse", start_commit, check=False).decode().strip():
            continue
        files = set(filter(None, git(repo_path, "diff", "--name-only", "--no-renames", "-z",
                                     parents[0], sha).decode().split("\0")))
        if edited & files:
            matches.append({"commit": sha, "base": parents[0], "shared_files": sorted(edited & files),
                            "unexplained_files": sorted(files ^ edited)})
    if not matches:
        return out("unlinked", ["no_descendant_commit_in_window"])
    if len(matches) > 1:
        return out("review", ["multiple_commits"], matches)
    if matches[0]["unexplained_files"]:
        return out("review", ["unexplained_files"], matches)
    return out("linked", [], matches)


def import_session(path, repo_path, consent, ledger=None, dry_run=True):
    """`consent` = {"granted": true, "by": who, "scope": what}. Unconsented files are not read."""
    if not (consent and consent.get("granted") is True and consent.get("by") and consent.get("scope")):
        return {"disposition": "rejected", "reasons": ["no_consent"]}
    record = normalize(path)
    session_key = digest([FORMAT_VERSION, record["session_id"]])
    result = link(record, repo_path)
    disposition = {"linked": "eligible", "review": "needs_review"}.get(result["status"], "excluded")
    entry = {"session_key": session_key, "content_digest": digest(record),
             "kind": "session_backed", "disposition": disposition, "reasons": result["reasons"],
             "link": result, "redactions": record["redactions"], "gaps": record["gaps"],
             "consent": consent}
    if ledger is not None:
        ledger = Path(ledger)
        seen = [json.loads(x) for x in ledger.read_text().splitlines()] if ledger.exists() else []
        if record["session_id"] and any(e["session_key"] == session_key for e in seen):
            entry.update(disposition="duplicate", reasons=["session_already_imported"])
        if not dry_run:
            with ledger.open("a") as handle:
                handle.write(json.dumps(entry, sort_keys=True) + "\n")
    return {**entry, "record": record}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Dry-run one consented session. Prints no prompts.")
    parser.add_argument("session")
    parser.add_argument("repo")
    parser.add_argument("--consent-by", required=True)
    parser.add_argument("--consent-scope", required=True)
    args = parser.parse_args(argv)
    result = import_session(args.session, args.repo, {
        "granted": True, "by": args.consent_by, "scope": args.consent_scope})
    result.pop("record", None)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
