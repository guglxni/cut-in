"""Controlled, synthetic reports. No model was run and no price here is real."""

import copy
import tempfile
import threading
import unittest
from pathlib import Path

from services.common import digest
from services.control.gate import Refused, Staging, corpus_digest, judge

CASES = ["c1", "c2", "c3"]
POLICY = {
    "target": "staging", "selector": "v1", "applicability": "has-both-probe-kinds",
    "fallback": "premium-restart", "reference": "premium-from-start",
    "candidate_models": ["cheap", "premium"], "reference_models": ["premium"],
    "budget": {"seconds": 600}, "corpus_digest": corpus_digest(CASES), "case_ids": CASES,
    "currency": "USD", "min_clusters": 3, "min_valid_coverage": 1.0, "max_quality_loss": 0.0,
    "min_savings": 0.2,
}


def report(policy=POLICY):
    def arm(case, name, usd, model, grade="resolved"):
        return {"grade": grade, "critical": False, "ledger": [
            {"id": f"{name}-{case}", "usd": usd, "status": "settled", "model": model}]}

    return {"policy_digest": digest(policy), "corpus_digest": policy["corpus_digest"],
            "cohort": "heldout", "budget": policy["budget"],
            "models": {"candidate": policy["candidate_models"],
                       "reference": policy["reference_models"]},
            "cases": [{"case_id": c, "cluster_id": c, "applicable": c != "c3",
                       "candidate": arm(c, "cand", "0.10", "cheap"),
                       "reference": arm(c, "ref", "1.00", "premium")} for c in CASES]}


class JudgeTest(unittest.TestCase):
    def decide(self, mutate):
        body = report()
        mutate(body)
        return judge(POLICY, body)

    def test_pass_reports_exact_costs_and_raw_pairs(self):
        result = judge(POLICY, report())
        self.assertEqual((result["decision"], result["measures"]["candidate_usd"]), ("pass", "0.30"))
        self.assertEqual(result["measures"]["savings"], "0.9000")
        self.assertEqual((result["measures"]["n11"], result["measures"]["applicable"]), (3, 2))

    def test_negative_controls(self):
        def first(r, arm="candidate"): return r["cases"][0][arm]
        cases = {
            ("block", "critical_regression"): lambda r: first(r).update(critical=True),
            ("block", "quality_loss"): lambda r: first(r).update(grade="unresolved"),
            ("block", "savings_below_minimum"):
                lambda r: first(r)["ledger"][0].update(usd="5.00"),
            ("insufficient_evidence", "unsettled_price"):
                lambda r: first(r)["ledger"][0].update(status="pending"),
            ("insufficient_evidence", "missing_price"): lambda r: first(r).update(ledger=[]),
            ("insufficient_evidence", "missing_ledger_id"):
                lambda r: first(r)["ledger"][0].pop("id"),
            ("insufficient_evidence", "duplicate_cost_row"):
                lambda r: first(r)["ledger"].append(first(r)["ledger"][0]),
            ("insufficient_evidence", "wrong_model"):
                lambda r: first(r)["ledger"][0].update(model="other"),
            ("insufficient_evidence", "unreadable_price"):
                lambda r: first(r)["ledger"][0].update(usd="NaN"),
            ("insufficient_evidence", "insufficient_valid_coverage"):
                lambda r: first(r).update(grade="invalid"),
            ("insufficient_evidence", "cohort_incomplete_or_altered"): lambda r: r["cases"].pop(),
            ("insufficient_evidence", "not_heldout"): lambda r: r.update(cohort="demo"),
            ("insufficient_evidence", "stale_or_foreign_policy"):
                lambda r: r.update(policy_digest="0" * 64),
            ("insufficient_evidence", "budget_mismatch"): lambda r: r.update(budget={"seconds": 9}),
            ("insufficient_evidence", "malformed_report"): lambda r: r["cases"][0].pop("reference"),
        }
        for (decision, reason), mutate in cases.items():
            result = self.decide(mutate)
            self.assertEqual(result["decision"], decision, reason)
            self.assertIn(reason, result["reasons"])

    def test_malformed_evidence_and_policies_hold(self):
        for key, value in (("case_ids", [[]]), ("min_clusters", "3"), ("candidate_models", "cheap")):
            with self.subTest(key=key):
                self.assertEqual(judge({**POLICY, key: value}, report())["decision"], "insufficient_evidence")
        for key, value in (("critical", None), ("grade", {}), ("ledger", ["missing"])):
            result = self.decide(lambda r: r["cases"][0]["candidate"].update({key: value}))
            self.assertEqual(result["decision"], "insufficient_evidence")
        self.assertEqual(judge(POLICY, [])["reasons"], ["malformed_report"])
        result = self.decide(lambda r: r["cases"][0].pop("applicable"))
        self.assertEqual(result["reasons"], ["malformed_report"])

    def test_threshold_uses_unrounded_ledger(self):
        body = report()
        for case in body["cases"]:
            case["candidate"]["ledger"][0]["usd"] = "0.8" + "0" * 40 + "1"
        result = judge(POLICY, body)
        self.assertEqual(result["measures"]["savings"], "0.2000")
        self.assertEqual(result["reasons"], ["savings_below_minimum"])

    def test_near_duplicates_do_not_count_as_separate_clusters(self):
        def merge(r):
            for case in r["cases"]:
                case["cluster_id"] = "same"
        self.assertIn("insufficient_clusters", self.decide(merge)["reasons"])

    def test_one_case_policy_cannot_be_frozen(self):
        single = {**POLICY, "case_ids": ["c1"], "corpus_digest": corpus_digest(["c1"]),
                  "min_clusters": 1}
        self.assertEqual(judge(single, report())["reasons"], ["single_case_policy"])


class StagingTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "s.db"
        self.store = Staging(self.path, ["maintainer"])
        self.addCleanup(self.store.close)
        self.policy = self.store.freeze(POLICY)

    def test_hold_leaves_pointer_and_pass_promotes_once(self):
        bad = report()
        bad["cases"][0]["candidate"]["grade"] = "unresolved"
        held = self.store.evaluate(self.policy, bad)
        for actor, reason, evaluation in (("maintainer", "block", held["evaluation_id"]),
                                          ("stranger", "unauthorized", held["evaluation_id"])):
            with self.assertRaises(Refused) as caught:
                self.store.promote(evaluation, actor, 0)
            self.assertEqual(caught.exception.reason, reason)
        self.assertEqual(self.store.active("staging")["revision"], 0)
        good = self.store.evaluate(self.policy, report())
        receipt = self.store.promote(good["evaluation_id"], "maintainer", 0)
        self.assertEqual((receipt["revision"], receipt["policy_digest"]), (1, self.policy))
        with self.assertRaises(Refused):
            self.store.promote(good["evaluation_id"], "maintainer", 1)
        self.assertEqual(self.store.refusals(), ["block", "unauthorized", "already_promoted"])

    def test_lost_response_is_recoverable_without_moving_the_pointer(self):
        evaluated = self.store.evaluate(self.policy, report())["evaluation_id"]
        receipt = self.store.promote(evaluated, "maintainer", 0, request_id="retry")
        reopened = Staging(self.path, ["maintainer"])
        self.addCleanup(reopened.close)
        rollback = reopened.rollback("staging", 0, "maintainer", 1, request_id="restore")
        self.assertEqual(reopened.promote(evaluated, "maintainer", 0, request_id="retry"), receipt)
        self.assertEqual(reopened.rollback("staging", 0, "maintainer", 1, request_id="restore"), rollback)
        self.assertEqual(len(reopened.history("staging")), 2)
        with self.assertRaisesRegex(Refused, "request_conflict"):
            reopened.rollback("staging", 0, "maintainer", 2, request_id="retry")

    def test_two_concurrent_promotions_one_wins(self):
        second_policy = {**POLICY, "selector": "v2"}
        ids = [self.store.evaluate(self.policy, report())["evaluation_id"],
               self.store.evaluate(self.store.freeze(second_policy),
                                   report(copy.deepcopy(second_policy)))["evaluation_id"]]
        barrier, outcomes = threading.Barrier(2), []

        def promote(evaluation_id):
            store = Staging(self.path, ["maintainer"])
            barrier.wait()
            try:
                store.promote(evaluation_id, "maintainer", 0)
                outcomes.append("won")
            except Refused as refusal:
                outcomes.append(refusal.reason)
            finally:
                store.close()

        threads = [threading.Thread(target=promote, args=(i,)) for i in ids]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(sorted(outcomes), ["revision_conflict", "won"])


if __name__ == "__main__":
    unittest.main()
