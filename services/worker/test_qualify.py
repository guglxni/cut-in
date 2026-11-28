"""Synthetic repositories only."""

import itertools
import sys
import unittest

from services.testing import make_repo
from services.worker.grading import grade
from services.worker.layouts import PYTEST
from services.worker.qualify import layout_reasons, qualify
from services.worker.runners import LocalRunner, Run
from services.worker.test_grading import HAS_PYTEST, patch_from

PROJECT = {"pyproject.toml": "[project]\nname='d'\n", "uv.lock": "",
           "pkg.py": "def add(a, b):\n    return a - b\n\ndef name():\n    return 'x'\n",
           "tests/test_old.py": "from pkg import name\n\ndef test_name():\n    assert name() == 'x'\n"}
FIX = {"pkg.py": PROJECT["pkg.py"].replace("a - b", "a + b"),
       "tests/test_add.py": "import pytest\nfrom pkg import add\n\n"
       "@pytest.mark.parametrize('a', [1, 2])\ndef test_add(a):\n    assert add(a, 1) == a + 1\n"}
REPRO = {"id": "p1", "kind": "reproduction", "source": "issue",
         "node_id": "probes.test_issue::test_issue",
         "files": {"probes/test_issue.py": "from pkg import add\n\ndef test_issue():\n"
                                           "    assert add(5, 5) == 10\n"}}
KEEP = {"id": "p2", "kind": "preservation", "source": "preexisting_test",
        "node_id": "tests.test_old::test_name"}


@unittest.skipUnless(HAS_PYTEST, "pytest not installed")
class RealPytestTest(unittest.TestCase):
    def setUp(self):
        self.repo, (self.base, self.fix) = make_repo(self, PROJECT, FIX)
        self.runner = LocalRunner(sys.executable, PYTEST, trusted_fixture=True)

    def qualify(self, probes=(), base=None, fix=None):
        return qualify(self.repo, base or self.base, fix or self.fix, self.runner, probes, runs=2)

    def test_stable_classification_keeps_parameter_variants(self):
        result = self.qualify([REPRO, KEEP])
        self.assertEqual(result["private"]["FAIL_TO_PASS"],
                         ["tests.test_add::test_add[1]", "tests.test_add::test_add[2]"])
        self.assertEqual(result["private"]["PASS_TO_PASS"], ["tests.test_old::test_name"])
        self.assertTrue(result["probe_suite"]["eligible"], result["probe_suite"]["reasons"])
        self.assertEqual(result["warnings"], [])
        manifest = result["private"]["manifest"]
        gold = patch_from(self.repo, self.base, {"pkg.py": FIX["pkg.py"]})
        self.assertEqual(grade(self.repo, manifest, gold, self.runner)["verdict"], "resolved")

    def test_overlapping_and_wrong_outcome_probes_do_not_block_native_qualification(self):
        copied = {**REPRO, "files": {"probes/test_issue.py": FIX["tests/test_add.py"]}}
        result = self.qualify([copied, KEEP])
        self.assertTrue(result["qualified"])
        self.assertEqual(result["probe_suite"]["reasons"], ["p1:probe_overlaps_hidden"])
        passing = {**REPRO, "files": {"probes/test_issue.py": "def test_issue():\n    pass\n"}}
        self.assertEqual(self.qualify([passing, KEEP])["probe_suite"]["reasons"],
                         ["p1:base_outcome_not_failed"])
        self.assertEqual(self.qualify([KEEP])["probe_suite"]["reasons"], ["no_reproduction_probe"])

    def test_collection_only_signal_is_flagged(self):
        repo, (base, fix) = make_repo(self, PROJECT, {
            "pkg.py": PROJECT["pkg.py"] + "\ndef _helper():\n    return 1\n",
            "tests/test_helper.py": "from pkg import _helper\n\ndef test_h():\n    assert _helper() == 1\n"})
        result = qualify(repo, base, fix, self.runner, runs=2)
        self.assertEqual(result["warnings"], ["regression_signal_is_collection_only"])


class TypedReasonTest(unittest.TestCase):
    def fake(self, outcomes):
        sequence = itertools.cycle(outcomes)

        def runner(tree, paths=None):
            return next(sequence)

        runner.isolation = "fake"
        return runner

    def test_layouts(self):
        repo, (sha,) = make_repo(self, {"a.py": "\n"})
        self.assertEqual(layout_reasons(repo, sha),
                         ["no_project_file", "no_tests_directory", "unlocked_dependencies"])
        repo, (sha,) = make_repo(self, {
            **PROJECT, "pyproject.toml": "[tool.pytest.ini_options]\ntestpaths=['tests','other']\n"})
        self.assertEqual(layout_reasons(repo, sha), ["unsupported_test_roots"])

    def test_rejections(self):
        repo, (base, fix) = make_repo(self, PROJECT, FIX)

        def reasons(*outcomes):
            return qualify(repo, base, fix, self.fake(outcomes), runs=2)["reasons"]

        self.assertEqual(reasons(Run("unknown")), ["base_unknown_runner_status"])
        self.assertEqual(reasons(Run("timeout")), ["base_timeout"])
        self.assertEqual(reasons(Run("ok", {"t::a": "passed"})), ["no_fail_to_pass"])
        self.assertEqual(reasons(Run("ok", {"t::a": "passed"}), Run("ok", {"t::a": "failed"})),
                         ["flaky"])
        code_only, (b, f) = make_repo(self, PROJECT, {"pkg.py": "x = 1\n"})
        self.assertEqual(qualify(code_only, b, f, self.fake([Run("ok")]), runs=2)["reasons"],
                         ["no_test_change"])


if __name__ == "__main__":
    unittest.main()
