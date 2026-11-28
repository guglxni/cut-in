"""Synthetic repositories only. Real pytest runs only code these tests write."""

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

from services.testing import make_repo, write
from services.worker.grading import grade, public_receipt
from services.worker.layouts import PYTEST
from services.worker.runners import DockerRunner, LocalRunner, Run
from services.worker.workspace import checkout, net_patch, overlay_between

HAS_PYTEST = importlib.util.find_spec("pytest") is not None

BASE = {"pkg.py": "def add(a, b):\n    return a - b\n\ndef name():\n    return 'x'\n",
        "tests/test_old.py": "from pkg import name\n\ndef test_name():\n    assert name() == 'x'\n"}
FIX = {"pkg.py": "def add(a, b):\n    return a + b\n\ndef name():\n    return 'x'\n",
       "tests/test_add.py": "from pkg import add\n\ndef test_add():\n    assert add(2, 3) == 5\n"}
IDS = ["tests.test_add::test_add", "tests.test_old::test_name"]


def patch_from(repo, base, files):
    """A diff from `base` that writes `files`, built the same way a draft would be captured."""
    from services.common import git
    with tempfile.TemporaryDirectory() as tree:
        checkout(repo, base, tree)
        git(tree, "init", "-q")
        git(tree, "add", "-A", "-f")
        git(tree, "commit", "-qm", "b")
        write(tree, files)
        git(tree, "add", "-A", "-f")
        return git(tree, "diff", "--cached", "--binary", "HEAD").decode()


class Fixture(unittest.TestCase):
    def setUp(self):
        self.repo, (self.base, self.fix) = make_repo(self, BASE, FIX)
        self.manifest = {"base": self.base, "layout": "pytest", "mandatory": IDS, "runs": 2,
                         "overlay": overlay_between(self.repo, self.base, self.fix, PYTEST)}
        self.good = patch_from(self.repo, self.base, {"pkg.py": FIX["pkg.py"]})


@unittest.skipUnless(HAS_PYTEST, "pytest not installed")
class RealRunnerTest(Fixture):
    def grade(self, patch):
        runner = LocalRunner(sys.executable, PYTEST, trusted_fixture=True)
        return grade(self.repo, self.manifest, patch, runner)

    def test_good_and_bad_patches_get_distinct_verdicts(self):
        self.assertEqual(self.grade(self.good)["verdict"], "resolved")
        self.assertEqual(self.grade("")["verdict"], "unresolved")

    def test_suffix_alone_is_not_the_complete_patch(self):
        draft = patch_from(self.repo, self.base, {"pkg.py": BASE["pkg.py"].replace("a - b", "a * b")})
        with tempfile.TemporaryDirectory() as tree:
            write(tree, {"pkg.py": BASE["pkg.py"].replace("a - b", "a * b")})
            from services.common import git
            git(tree, "init", "-q")
            git(tree, "add", "-A")
            git(tree, "commit", "-qm", "draft")
            write(tree, {"pkg.py": FIX["pkg.py"]})
            suffix = git(tree, "diff", "HEAD").decode()
        self.assertEqual(self.grade(suffix)["reason"], "patch_does_not_apply")
        complete = net_patch(self.repo, self.base, [draft, suffix])
        self.assertEqual(self.grade(complete)["verdict"], "resolved")

    def test_candidate_cannot_edit_tests_to_pass(self):
        cheat = patch_from(self.repo, self.base, {
            "tests/test_add.py": "def test_add():\n    pass\n",
            "tests/test_old.py": "def test_name():\n    pass\n"})
        receipt = self.grade(cheat)
        self.assertEqual((receipt["verdict"], receipt["stripped_test_edits"]), ("unresolved", 2))

    def test_import_break_is_invalid_not_unresolved(self):
        broken = patch_from(self.repo, self.base, {"pkg.py": "def broken(:\n"})
        receipt = self.grade(broken)
        self.assertEqual((receipt["verdict"], receipt["reason"]), ("invalid", "collection_error"))

    def test_missing_mandatory_id(self):
        self.manifest["mandatory"] = IDS + ["tests.test_add::test_absent"]
        self.assertEqual(self.grade(self.good)["reason"], "missing_ids")

    def test_public_receipt_has_no_hidden_names(self):
        shown = json.dumps(public_receipt(self.grade("")))
        for secret in ("test_add", "assert add", "tests/"):
            self.assertNotIn(secret, shown)


class BoundaryTest(Fixture):
    """Standard library only."""

    def fake(self, *runs):
        sequence = iter(runs)

        def runner(tree, paths=None):
            return next(sequence)

        runner.isolation = "fake"
        return grade(self.repo, self.manifest, self.good, runner)

    def test_prohibited_and_unsupported_patches(self):
        cases = {
            "prohibited_harness_edit": {"conftest.py": "x = 1\n"},
            "binary_change": {"blob.bin": "a\0b"},
        }
        for reason, files in cases.items():
            receipt = grade(self.repo, self.manifest, patch_from(self.repo, self.base, files),
                            self._never())
            self.assertEqual((receipt["verdict"], receipt["reason"]), ("invalid", reason))
        shadow = patch_from(self.repo, self.base, {"pytest.py": "raise SystemExit(0)\n"})
        self.assertEqual(grade(self.repo, self.manifest, shadow, self._never())["reason"],
                         "prohibited_harness_edit")
        link = ("diff --git a/l b/l\nnew file mode 120000\n--- /dev/null\n+++ b/l\n"
                "@@ -0,0 +1 @@\n+/etc/passwd\n\\ No newline at end of file\n")
        self.assertEqual(grade(self.repo, self.manifest, link, self._never())["reason"],
                         "unsupported_file_mode")
        escape = ("diff --git a/../x b/../x\nnew file mode 100644\n--- /dev/null\n+++ b/../x\n"
                  "@@ -0,0 +1 @@\n+x\n")
        self.assertEqual(grade(self.repo, self.manifest, escape, self._never())["verdict"], "invalid")

    def _never(self):
        def runner(tree, paths=None):
            raise AssertionError("an invalid patch must not run")

        runner.isolation = "fake"
        return runner

    def test_infrastructure_and_instability_are_unavailable(self):
        passing = Run("ok", dict.fromkeys(IDS, "passed"))
        self.assertEqual(self.fake(Run("timeout"))["reason"], "timeout")
        self.assertEqual(self.fake(Run("infrastructure"))["verdict"], "unavailable")
        unknown = self.fake(Run("unexpected", passing.results))
        self.assertEqual((unknown["verdict"], unknown["reason"]), ("unavailable", "unknown_runner_status"))
        self.assertNotIn("internal", public_receipt({**unknown, "internal": {"fixture": "private"}}))
        flaky = Run("ok", {**passing.results, IDS[0]: "failed"})
        self.assertEqual(self.fake(passing, flaky)["reason"], "unstable")

    def test_checkout_is_complete_despite_export_ignore(self):
        repo, (sha,) = make_repo(self, {".gitattributes": "tests/ export-ignore\n", "tests/t.py": "x\n"})
        with tempfile.TemporaryDirectory() as tree:
            checkout(repo, sha, tree)
            self.assertTrue((Path(tree) / "tests/t.py").is_file())

    def test_container_has_no_network_and_needs_a_pinned_image(self):
        with self.assertRaises(ValueError):
            DockerRunner("python:3.12", PYTEST)
        command = DockerRunner("img@sha256:" + "0" * 64, PYTEST).command("/t", "/o", ["tests"], "n")
        joined = " ".join(command)
        for flag in ("--network none", "--read-only", "--cap-drop ALL", "--pull never", "/t:/work:ro"):
            self.assertIn(flag, joined)
        with self.assertRaises(ValueError):
            LocalRunner(sys.executable, PYTEST, trusted_fixture=False)


if __name__ == "__main__":
    unittest.main()
