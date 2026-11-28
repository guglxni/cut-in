"""Hand-written rollout rows and a throwaway repository. No real session content."""

import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from services.common import git
from services.control.codex import import_session, link, normalize, repo_name
from services.testing import make_repo, write

CONSENT = {"granted": True, "by": "owner", "scope": "this repository"}


class CodexTest(unittest.TestCase):
    def setUp(self):
        self.repo, (self.start,) = make_repo(self, {"a.py": "1\n", "b.py": "1\n"})
        git(self.repo, "remote", "add", "origin", "git@github.com:Example/Demo.git")
        self.branch = git(self.repo, "branch", "--show-current").decode().strip()
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dir = Path(directory.name)

    def commit(self, files):
        write(self.repo, files)
        git(self.repo, "commit", "-qam", "c")

    def session(self, name="s", patched=("a.py",), **meta_git):
        now = datetime.now(timezone.utc)
        info = {"branch": self.branch, "commit_hash": self.start,
                "repository_url": "https://github.com/example/demo", **meta_git}
        info = {key: value for key, value in info.items() if value is not None}
        patch = "".join(f"*** Update File: /w/{p}\n" for p in patched)
        rows = [
            {"type": "session_meta", "payload": {
                "id": name, "cwd": "/w", "git": info,
                "timestamp": (now - timedelta(hours=1)).isoformat()}},
            {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [
                {"text": "<environment>x</environment>"}]}},
            {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [
                {"text": "fix a, tell a.person@example.com"}]}},
            {"type": "response_item", "timestamp": now.isoformat(), "payload": {
                "type": "custom_tool_call", "name": "apply_patch",
                "input": f"*** Begin Patch\n{patch}*** End Patch"}},
        ]
        path = self.dir / f"{name}.jsonl"
        path.write_text("\n".join(map(json.dumps, rows)) + "\nnot json\n")
        return path

    def test_exact_link_redaction_and_gaps(self):
        self.commit({"a.py": "2\n"})
        record = normalize(self.session())
        self.assertEqual(record["prompts"], ["fix a, tell [redacted]"])
        self.assertEqual((record["redactions"], record["gaps"]), (1, ["unreadable_line"]))
        result = link(record, self.repo)
        self.assertEqual((result["status"], result["commits"][0]["base"]), ("linked", self.start))

    def test_ambiguity_goes_to_review(self):
        self.commit({"a.py": "2\n", "b.py": "2\n"})
        self.assertEqual(link(normalize(self.session()), self.repo)["reasons"], ["unexplained_files"])
        self.commit({"a.py": "3\n"})
        self.assertEqual(link(normalize(self.session()), self.repo)["reasons"], ["multiple_commits"])

    def test_no_invented_links(self):
        self.commit({"a.py": "2\n"})
        for expected, changes in (("branch_not_found", {"branch": "nope"}),
                                  ("branch_not_found", {"branch": "--all"}),
                                  ("start_commit_unreadable", {"commit_hash": "--all"}),
                                  ("no_repository", {"repository_url": None}),
                                  ("no_start_commit", {"commit_hash": None}),
                                  ("wrong_repository", {"repository_url": "https://github.com/x/y"})):
            self.assertIn(expected, link(normalize(self.session(**changes)), self.repo)["reasons"])
        self.assertEqual(link(normalize(self.session(patched=("z.py",))), self.repo)["status"],
                         "unlinked")
        drifted = self.dir / "drift.jsonl"
        drifted.write_text('{"type":"new_format","payload":{}}\n')
        self.assertIn("unknown_format", normalize(drifted)["gaps"])

    def test_consent_dry_run_and_duplicates(self):
        self.commit({"a.py": "2\n"})
        ledger, path = self.dir / "ledger", self.session()
        self.assertEqual(import_session(path, self.repo, None, ledger)["reasons"], ["no_consent"])
        self.assertEqual(import_session(path, self.repo, CONSENT, ledger)["disposition"], "eligible")
        self.assertFalse(ledger.exists())
        import_session(path, self.repo, CONSENT, ledger, dry_run=False)
        self.assertEqual(import_session(path, self.repo, CONSENT, ledger)["disposition"], "duplicate")
        self.assertNotIn("a.person", ledger.read_text())
        self.assertEqual(repo_name("ssh://git@github.com/o/n.git"), "github.com/o/n")


if __name__ == "__main__":
    unittest.main()
