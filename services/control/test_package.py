"""Synthetic spec and files."""

import hashlib
import tempfile
from unittest.mock import patch
import unittest
from pathlib import Path

from services.control.package import build, problems, read_regular
from services.testing import write


class PackageTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / "repo"
        write(self.root, {"docs/e.json": "{}\n", "private/grader.json": "{}\n",
                          "docs/leak.md": "token ghp_" + "a" * 30 + "\n"})
        self.spec = {
            "approval": {"by": "m", "scope": "synthetic"},
            "pins": {"cut_in_commit": "c", "nasiko_commit": "n", "corpus_digest": "d"},
            "license": "x", "files": ["docs/e.json"], "reproduce": ["true"],
            "claims": [{"id": "1", "feature": "f", "cohort": "tooling", "status": "verified",
                        "evidence": ["docs/e.json"]}]}

    def test_builds_with_hashes(self):
        out = self.root.parent / "out"
        manifest = build(self.spec, self.root, out)
        self.assertEqual(len(manifest["files"]["docs/e.json"]), 64)
        self.assertIn("| f | tooling | verified |", (out / "README.md").read_text())

    def test_validated_bytes_are_the_bytes_published(self):
        def read_once(root, name):
            data = read_regular(root, name)
            (root / name).write_text("later edit")
            return data
        out = self.root.parent / "out"
        with patch("services.control.package.read_regular", side_effect=read_once):
            published = build(self.spec, self.root, out)
        expected = b"{}\n"
        self.assertEqual((out / "docs/e.json").read_bytes(), expected)
        self.assertEqual(published["files"]["docs/e.json"], hashlib.sha256(expected).hexdigest())

    def test_private_metadata_and_sidecars_refused(self):
        for path in ("hidden-grading/x", "a.sqlite-wal", ".git/config"):
            self.assertIn(f"private_path:{path}", problems({**self.spec, "files": [path]}, self.root))
        spec = {**self.spec, "reproduce": ["example " + "ghp_" + "a" * 30]}
        self.assertEqual(problems(spec, self.root), ["possible_secret:package_metadata"])

    def test_refusals(self):
        (self.root / "alias").symlink_to(self.root / "private", target_is_directory=True)
        for name in ("alias/grader.json", str(self.root / "docs/e.json"), "README.md"):
            self.assertTrue(problems({**self.spec, "files": [name]}, self.root))
        cases = {
            "not_approved": {"approval": {}},
            "missing_pin:corpus_digest": {"pins": {"cut_in_commit": "c", "nasiko_commit": "n"}},
            "private_path:private/grader.json": {"files": ["private/grader.json"]},
            "possible_secret:docs/leak.md": {"files": ["docs/leak.md"]},
            "outside_repository:../x": {"files": ["../x"]},
            "verified_without_packaged_evidence:1": {"files": ["docs/e.json"], "claims": [
                {**self.spec["claims"][0], "evidence": ["docs/other.json"]}]},
            "unverified_without_reason:1": {"claims": [
                {"id": "1", "feature": "f", "cohort": "coding", "status": "unverified"}]},
        }
        for expected, change in cases.items():
            found = problems({**self.spec, **change}, self.root)
            self.assertIn(expected, found)
            self.assertNotIn("ghp_", str(found))
        with self.assertRaises(ValueError):
            build({**self.spec, "approval": {}}, self.root, self.root.parent / "never")
        self.assertFalse((self.root.parent / "never").exists())


if __name__ == "__main__":
    unittest.main()
