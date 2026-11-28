"""All data here is synthetic and public: invented rooms, actors and recipients."""

import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path

from services.tools.fixture import Fixture, Rejected


class FixtureTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dir = Path(directory.name)
        self.now = 1000.0
        self.fx = self.open("a1")

    def open(self, attempt, file=None, actor="agent"):
        fx = Fixture(self.dir / f"{file or attempt}.db", "run1", attempt, actor, "reviewer",
                     bookings={"bk1": "Hall A"}, clock=lambda: self.now)
        self.addCleanup(fx.close)
        return fx

    def approved(self, proposal, fx=None):
        (fx or self.fx).approve(proposal["proposal_id"], proposal["digest"], "reviewer")
        return proposal["proposal_id"]

    def move(self, room="Hall B", key="k1"):
        return self.fx.commit(self.approved(self.fx.propose_move("bk1", room)), "agent", key)

    def refused(self, reason, call, *args):
        with self.assertRaises(Rejected) as caught:
            call(*args)
        self.assertEqual(caught.exception.reason, reason)

    def types(self):
        return [event["type"] for event in self.fx.events()]

    def test_commit_changes_state_and_records_ordered_events(self):
        proposal = self.fx.propose_move("bk1", "Hall B")
        self.assertEqual(self.fx.booking("bk1")["room"], "Hall A")
        receipt = self.fx.commit(self.approved(proposal), "agent", "k1")
        self.assertEqual(self.fx.booking("bk1"), {"booking_id": "bk1", "room": "Hall B", "revision": 2})
        self.assertEqual(self.types(), ["action.proposed", "approval.resolved", "action.committed"])
        events = self.fx.events()
        self.assertEqual([e["sequence"] for e in events], [1, 2, 3])
        self.assertEqual(events[-1]["correlation"]["action_id"], receipt["action_id"])

    def test_unapproved_and_wrong_identity_are_denied_without_mutation(self):
        proposal = self.fx.propose_move("bk1", "Hall B")
        pid = proposal["proposal_id"]
        self.refused("unapproved", self.fx.commit, pid, "agent", "k1")
        self.refused("unauthorized_approver", self.fx.approve, pid, proposal["digest"], "agent")
        self.refused("digest_mismatch", self.fx.approve, pid, "0" * 64, "reviewer")
        self.approved(proposal)
        self.refused("unauthorized_actor", self.fx.commit, pid, "intruder", "k1")
        self.refused("out_of_scope", self.fx.propose_move, "bk-other", "Hall B")
        self.assertEqual(self.fx.booking("bk1")["room"], "Hall A")
        self.assertEqual(self.types().count("action.denied"), 5)
        self.assertNotIn("action.committed", self.types())

    def test_expiry(self):
        pid = self.approved(self.fx.propose_move("bk1", "Hall B"))
        self.now += 301
        self.refused("proposal_expired", self.fx.commit, pid, "agent", "k1")
        later = self.fx.propose_move("bk1", "Hall B", ttl=900)
        self.approved(later)
        self.now += 301
        self.refused("approval_expired", self.fx.commit, later["proposal_id"], "agent", "k1")

    def test_cross_attempt_is_rejected_and_state_is_isolated(self):
        other = self.open("a2")
        pid = self.approved(self.fx.propose_move("bk1", "Hall B"))
        self.refused("unknown_proposal", other.commit, pid, "agent", "k1")
        self.fx.commit(pid, "agent", "k1")
        self.assertEqual(other.booking("bk1")["room"], "Hall A")
        self.refused("namespace_mismatch", self.open, "a2", "a1")
        self.refused("namespace_mismatch", self.open, "a1", "a1", "someone-else")

    def test_resource_version_conflict(self):
        first = self.approved(self.fx.propose_move("bk1", "Hall B"))
        second = self.approved(self.fx.propose_move("bk1", "Hall C"))
        self.fx.commit(first, "agent", "k1")
        self.refused("stale_resource", self.fx.commit, second, "agent", "k2")
        self.assertEqual(self.fx.booking("bk1")["room"], "Hall B")

    def test_correction_before_commit_cancels(self):
        pid = self.approved(self.fx.propose_move("bk1", "Hall B"))
        self.fx.revise_intent("hook1", "utt1")
        self.refused("proposal_superseded", self.fx.commit, pid, "agent", "k1")
        self.assertEqual(self.fx.booking("bk1")["room"], "Hall A")

    def test_commit_before_correction_is_preserved(self):
        receipt = self.move()
        self.fx.revise_intent("hook1", "utt1")
        self.assertEqual(self.fx.booking("bk1")["room"], "Hall B")
        self.assertEqual(self.fx.commit(receipt["proposal_id"], "agent", "k1"), receipt)

    def test_concurrent_correction_and_commit_serialize(self):
        for trial in range(20):
            fx = self.open(f"race{trial}")
            pid = self.approved(fx.propose_move("bk1", "Hall B"), fx)
            barrier = threading.Barrier(2)

            def correct():
                mine = Fixture(self.dir / f"race{trial}.db", "run1", f"race{trial}",
                               "agent", "reviewer")
                barrier.wait()
                mine.revise_intent("hook1", "utt1")
                mine.close()

            thread = threading.Thread(target=correct)
            thread.start()
            barrier.wait()
            try:
                fx.commit(pid, "agent", "k1")
            except Rejected as refusal:
                self.assertEqual(refusal.reason, "proposal_superseded")
            thread.join()
            types = [event["type"] for event in fx.events()]
            room = fx.booking("bk1")["room"]
            if "action.committed" in types:
                self.assertEqual(room, "Hall B")
                self.assertLess(types.index("action.committed"), types.index("intent.updated"))
            else:
                self.assertEqual(room, "Hall A")
                self.assertIn("action.denied", types)

    def test_duplicate_webhook_applies_once(self):
        self.assertEqual(self.fx.revise_intent("hook1", "utt1"), 2)
        self.assertEqual(self.fx.revise_intent("hook1", "utt1"), 2)
        self.refused("source_event_conflict", self.fx.revise_intent, "hook1", "utt2")
        self.assertEqual(self.types(), ["intent.updated"])

    def test_failure_during_commit_rolls_everything_back(self):
        pid = self.approved(self.fx.propose_move("bk1", "Hall B"))
        self.fx.db.execute(
            "CREATE TRIGGER boom BEFORE INSERT ON event WHEN NEW.body LIKE '%action.committed%' "
            "BEGIN SELECT RAISE(ABORT, 'boom'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            self.fx.commit(pid, "agent", "k1")
        self.assertEqual(self.fx.booking("bk1")["room"], "Hall A")
        self.assertNotIn("action.committed", self.types())
        self.fx.db.execute("DROP TRIGGER boom")
        self.fx.commit(pid, "agent", "k1")
        self.assertEqual(self.fx.booking("bk1")["room"], "Hall B")

    def test_lost_receipt_is_recovered_by_retry_after_reopen(self):
        receipt = self.move()
        reopened = self.open("a1")
        self.assertEqual(reopened.commit(receipt["proposal_id"], "agent", "k1"), receipt)
        self.assertEqual(reopened.booking("bk1")["revision"], 2)
        self.assertEqual(self.types().count("action.committed"), 1)

    def test_idempotency_key_reuse_for_another_proposal_conflicts(self):
        self.move()
        pid = self.approved(self.fx.propose_move("bk1", "Hall C"))
        self.refused("idempotency_conflict", self.fx.commit, pid, "agent", "k1")

    def test_same_notification_cannot_be_enqueued_twice(self):
        first = self.approved(self.fx.propose_notification("bk1", "guest"))
        second = self.approved(self.fx.propose_notification("bk1", "guest"))
        receipt = self.fx.commit(first, "agent", "n1")
        self.assertEqual(self.fx.commit(first, "agent", "n1"), receipt)
        self.refused("duplicate_notification", self.fx.commit, second, "agent", "n2")
        self.assertEqual(len(self.fx.outbox()), 1)
        self.move()
        third = self.approved(self.fx.propose_notification("bk1", "guest"))
        self.fx.commit(third, "agent", "n3")
        self.assertEqual([n["room"] for n in self.fx.outbox()], ["Hall A", "Hall B"])
        self.refused("no_change", self.fx.propose_move, "bk1", "Hall B")

    def test_compensation_keeps_history_and_reports_queued_notice(self):
        moved = self.move()
        self.fx.commit(self.approved(self.fx.propose_notification("bk1", "guest")), "agent", "n1")
        undo = self.fx.propose_compensation(moved["action_id"])
        self.refused("unapproved", self.fx.commit, undo["proposal_id"], "agent", "c1")
        receipt = self.fx.commit(self.approved(undo), "agent", "c1")
        self.assertEqual(self.fx.booking("bk1"), {"booking_id": "bk1", "room": "Hall A", "revision": 3})
        self.assertEqual(receipt["compensates"], moved["action_id"])
        self.assertEqual([n["room"] for n in receipt["unresolved_effects"]], ["Hall B"])
        self.assertIn("action.committed", self.types())
        self.assertEqual(self.types()[-1], "action.compensated")
        self.refused("stale_resource", self.fx.propose_compensation, moved["action_id"])
        self.refused("not_compensable", self.fx.propose_compensation, receipt["action_id"])


if __name__ == "__main__":
    unittest.main()
