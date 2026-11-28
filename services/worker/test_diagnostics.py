import unittest

from services.worker.diagnostics import diagnostic, grading, qualification, variant


class DiagnosticTest(unittest.TestCase):
    def test_real_layout_outcome_and_repeat_order(self):
        reasons = ["unsupported_test_runner", "no_tests_directory", "unlocked_dependencies"]
        expected = qualification({"qualified": False, "reasons": reasons})
        self.assertEqual(expected, qualification({"qualified": False, "reasons": reasons[::-1]}))
        self.assertEqual((expected["state"], expected["primary"]), ("unsupported", "no_tests_directory"))
        self.assertEqual(len(expected["secondary"]), 2)

    def test_limits_unknown_states_and_private_data(self):
        result = diagnostic("qualification", ["base_timeout", "private/path", "missing_price"],
                            digests=["private/path", "1" * 64, "sha256:" + "1" * 64])
        self.assertEqual((result["state"], result["primary"]), ("limit", "timeout"))
        self.assertEqual(result["evidence_digests"], ["sha256:" + "1" * 64])
        self.assertNotIn("private", str(result))
        self.assertEqual(grading({"verdict": "unresolved", "reason": "assertions_failed"})["state"], "measured_failure")
        self.assertEqual(grading({"verdict": "new"})["state"], "unavailable")

    def test_probe_and_grade_observations_are_distinct(self):
        row = {"state": "unavailable", "variant_digest": "sha256:" + "3" * 64,
               "probes": [{"probe_id": "public", "result": "fail"}]}
        result = variant(row, "flaky_probe")
        self.assertEqual(result["primary"], "flaky_probe")
        self.assertEqual(result["secondary"], ["visible_probe_failed"])
        self.assertEqual(result["stage"], "variant")
        self.assertEqual(variant({**row, "probes": [], "state": "untested"}, "variant_limit")["state"], "limit")
        self.assertEqual(grading({"verdict": "resolved", "reason": ""})["primary"], "completed")
