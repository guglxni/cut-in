"""Synthetic repositories and decisions. Nothing here is a real case."""

import json
import tempfile
import unittest

from services.control.admission import Corpus, classify, scan
from services.common import git
from services.testing import make_repo, write

BASE = {"pkg/m.py": "def f():\n    return 1\n", "tests/test_m.py": "def test_a():\n    pass\n"}
FIX = {"pkg/m.py": "def f():\n    return 2\n",
       "tests/test_m.py": "def test_a():\n    pass\n\ndef test_b():\n    pass\n"}
PROBES = [{"kind": "reproduction", "source": "issue", "description": "f returns 2"},
          {"kind": "preservation", "source": "preexisting_test", "description": "test_a passes"}]
DECISION = {"rights": {"decision": "permitted", "basis": "synthetic"}, "reviewer": "r",
            "ruling": "admit", "probes": PROBES,
            "issue": {"locator": "test://1", "prompt": "f should return 2"}}


class AdmissionTest(unittest.TestCase):
    def setUp(self):
        self.repo, self.shas = make_repo(self, BASE, FIX)
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.corpus = Corpus(directory.name)

    def admit(self, **changes):
        return self.corpus.admit(self.repo, "synthetic/demo", self.shas[1], {**DECISION, **changes})

    def test_screen_reasons(self):
        repo, shas = make_repo(self, BASE, {"pkg/m.py": "x = 1\n"}, {"tests/test_n.py": "y\n"},
                               {"pyproject.toml": "[x]\n", "pkg/m.py": "x = 2\n",
                                "tests/test_m.py": "z\n"})
        self.assertEqual(classify(repo, shas[1])["reasons"], ["no_test_change"])
        self.assertEqual(classify(repo, shas[2])["reasons"], ["no_python_code_change"])
        self.assertEqual(classify(repo, shas[3])["reasons"], ["harness_change"])
        self.assertEqual(classify(repo, shas[0])["reasons"], ["no_parent"])
        result = scan(repo)
        self.assertEqual((result["scanned"], result["screened_in"]), (4, 0))

    def test_public_record_hides_the_fix_and_survives_reimport(self):
        entry = self.admit()
        self.assertEqual(entry["disposition"], "admitted")
        public = (self.corpus.root / "public" / f"{entry['source_id']}.json").read_text()
        for secret in (self.shas[1], "tests/test_m.py", "def f()", "test_b"):
            self.assertNotIn(secret, public)
        self.assertEqual(json.loads(public)["base"], self.shas[0])
        again = self.corpus.admit(self.repo, "synthetic/demo", self.shas[1][:10], DECISION)
        self.assertEqual((again["disposition"], again["source_id"]), ("duplicate", entry["source_id"]))

    def test_rights_ambiguity_and_consent_are_rejected_and_stay_in_funnel(self):
        self.assertIn("missing_rights", self.admit(rights={})["reasons"])
        self.assertEqual(self.admit(ruling="ambiguous")["reasons"], ["ambiguous"])
        self.assertEqual(self.admit(session={"consent": False})["reasons"], ["session_without_consent"])
        self.assertEqual(self.corpus.funnel()["rejected"], 3)
        self.assertEqual(list((self.corpus.root / "public").iterdir()), [])

    def test_merged_pull_request_is_screened_as_one_change(self):
        repo, shas = make_repo(self, BASE)
        git(repo, "checkout", "-qb", "topic")
        write(repo, {"pkg/m.py": "def f():\n    return 3\n"})
        git(repo, "commit", "-qam", "code")
        write(repo, {"tests/test_m.py": "def test_c():\n    pass\n"})
        git(repo, "commit", "-qam", "test")
        git(repo, "checkout", "-q", "-")
        git(repo, "merge", "-q", "--no-ff", "-m", "merge", "topic")
        result = scan(repo)
        self.assertEqual(result["screened_in"], 1)
        self.assertEqual(result["candidates"][0]["base"], shas[0])

    def test_valid_task_without_visible_probe_is_handoff_ineligible(self):
        entry = self.admit(probes=PROBES[:1])
        self.assertEqual(entry["handoff_reasons"], ["no_preservation_probe"])
        self.assertEqual(self.corpus.funnel()["probes_documented"], 0)

    def test_only_reviewed_probe_fields_are_exported(self):
        probe = {**PROBES[0], "operator_note": "private sentinel"}
        entry = self.admit(probes=[probe, {**PROBES[1], "description": {"note": "private sentinel"}}])
        task = json.loads((self.corpus.root / "public" / f"{entry['source_id']}.json").read_text())
        self.assertEqual(task["probes"], PROBES[:1])
        self.assertEqual(self.corpus.ledger.stat().st_mode & 0o777, 0o600)


if __name__ == "__main__":
    unittest.main()
