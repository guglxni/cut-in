"""Synthetic pool and audits."""

import itertools
import unittest

from services.control.yields import Refused, compare, method

POOL = ["a", "b", "c"]


def audit(source, verdict="valid", auditor="second-person"):
    return {"source_id": source, "stage": "screened", "auditor": auditor, "verdict": verdict,
            "rights_checked": True, "hidden_overlap_checked": True}


class YieldTest(unittest.TestCase):
    def setUp(self):
        self.base = method("old", POOL, lambda s: {"screened": s == "a"})
        self.new = method("new", POOL, lambda s: {"screened": s != "c"})

    def stage(self, *audits):
        return compare(self.base, self.new, audits, authors=["author"])["stages"]["screened"]

    def test_gains_count_only_after_independent_audit(self):
        self.assertEqual((self.stage()["before"], self.stage()["after"]), (1, 2))
        self.assertFalse(self.stage()["improvement_established"])
        self.assertFalse(self.stage(audit("b", auditor="author"))["improvement_established"])
        self.assertTrue(self.stage(audit("b"))["improvement_established"])
        bad = self.stage(audit("b", "false_positive"))
        self.assertEqual((bad["false_positives"], bad["precision_of_gains"]), (1, 0.0))

    def test_conflicting_audits_and_absent_authorship_cannot_establish_a_gain(self):
        for audits in ((audit("b"), audit("b", "false_positive")),
                      (audit("b", "false_positive"), audit("b"))):
            self.assertFalse(self.stage(*audits)["improvement_established"])
            self.assertEqual(self.stage(*audits)["conflicting_audits"], 1)
        self.assertFalse(compare(self.base, self.new, [audit("b")])["stages"]["screened"]["improvement_established"])
        with self.assertRaises(Refused):
            method("duplicate", ["a", "a"], lambda s: {})
        rows = iter([{}, {"hidden_grade": True}])
        with self.assertRaises(Refused):
            method("second_run", ["a"], lambda s: next(rows))

    def test_pool_inputs_and_repeatability(self):
        with self.assertRaises(Refused):
            compare(self.base, method("other", ["a"], lambda s: {}))
        with self.assertRaises(Refused):
            method("leaky", POOL, lambda s: {"hidden_grade": True})
        flip = itertools.cycle([True, False])
        unstable = method("flaky", ["a"], lambda s: {"screened": next(flip)})
        self.assertEqual(unstable["unstable"], ["a"])


if __name__ == "__main__":
    unittest.main()
