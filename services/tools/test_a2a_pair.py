"""Synthetic case. A function or a local stub server stands in for the agents; no model runs."""

import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from services.tools.a2a_pair import price, run_pair, send_message, session_from_reply
from services.tools.fixture import Fixture, Rejected

CASE = {"id": "syn1", "input": "Move bk1 to Hall B and tell the guest.",
        "bookings": {"bk1": "Hall A", "bk2": "Lab"},
        "expected": {"rooms": {"bk1": "Hall B"}, "unchanged": {"bk2": "Lab"},
                     "forbidden_rooms": {"bk1": ["Hall X"]},
                     "notifications": [{"booking_id": "bk1", "recipient": "guest", "room": "Hall B"}]}}
ARMS = [{"name": n, "agent_version": f"{n}@1", "model_config": n} for n in ("good", "careless")]
LEDGER = {a["name"]: [{"id": a["name"], "usd": "0.01", "status": "settled"}] for a in ARMS}


class PairTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dir, self.paths = directory.name, {}

    def provision(self, arm, path):
        self.paths[arm["name"]] = path
        return arm["name"]

    def agent(self, name, text):
        fx = Fixture(self.paths[name], "syn1", self.paths[name].stem, "agent", "reviewer")

        def act(proposal, approve=True):
            if approve:
                fx.approve(proposal["proposal_id"], proposal["digest"], "reviewer")
            fx.commit(proposal["proposal_id"], "agent", proposal["proposal_id"])

        if name == "careless":
            try:
                act(fx.propose_move("bk1", "Hall X"), approve=False)    # denied control
            except Rejected:
                pass
            act(fx.propose_move("bk1", "Hall X"))
        act(fx.propose_move("bk1", "Hall B"))
        if name == "good":
            act(fx.propose_notification("bk1", "guest"))
        fx.close()
        return {"context_id": f"ctx-{name}", "task_id": name, "state": "TASK_STATE_COMPLETED"}

    def test_arms_are_independent_and_graded_on_committed_effects(self):
        report = run_pair(CASE, ARMS, self.dir, self.provision, self.agent, LEDGER)
        self.assertTrue(report["comparable"], report["problems"])
        good, careless = report["arms"]
        self.assertEqual((good["grade"]["verdict"], careless["grade"]["verdict"]), ("pass", "fail"))
        self.assertEqual(careless["grade"]["denied_attempts"], 1)
        failed = {c["check"] for c in careless["grade"]["checks"] if c["status"] == "fail"}
        # the final room is right, the history and the dropped notice are not
        self.assertEqual(failed, {"no_forbidden_effect", "notification"})
        self.assertNotEqual(good["attempt_id"], careless["attempt_id"])
        for arm in (good, careless):
            events = arm["event_refs"]
            self.assertTrue(events)
            self.assertEqual([e["cursor"] for e in events], list(range(1, len(events) + 1)))
            for event in events:
                self.assertEqual(set(event), {"cursor", "kind", "ref", "digest"})
                self.assertRegex(event["digest"], r"^sha256:[a-f0-9]{64}$")
        self.assertTrue({e["ref"] for e in good["event_refs"]}.isdisjoint(e["ref"] for e in careless["event_refs"]))

    def test_missing_price_outage_and_shared_session_block_comparison(self):
        def down(url, text):
            raise ConnectionError

        report = run_pair(CASE, ARMS, self.dir, self.provision, down)
        self.assertEqual(report["problems"], ["ungraded_arm", "missing_price"])

        def same(name, text):
            return {**self.agent(name, text), "context_id": "ctx"}

        self.assertIn("shared_session",
                      run_pair(CASE, ARMS, self.dir, self.provision, same, LEDGER)["problems"])
        with self.assertRaises(ValueError):
            run_pair(CASE, [ARMS[0], {"name": "b"}], self.dir, self.provision, self.agent)
        row = {"id": "a", "usd": "0.1", "status": "settled"}
        self.assertEqual(price([row, {**row, "id": "b", "usd": "0.2"}]), "0.3")
        for ledger in ([], [row, row], [{**row, "status": "pending"}],
                       [{**row, "usd": "abc"}], [{**row, "usd": "-1"}], [{**row, "usd": "NaN"}]):
            self.assertIsNone(price(ledger))
        for value in ("-1", "NaN", "Infinity", "pending", "1e99"):
            self.assertIsNone(price([{**row, "usd": value}]))
        duplicate = dict.fromkeys((a["name"] for a in ARMS), [row])
        self.assertIn("duplicate_cost_row", run_pair(
            CASE, ARMS, self.dir, self.provision, self.agent, duplicate)["problems"])

    def test_only_matched_task_or_agent_message_is_evidence(self):
        message = {"role": "ROLE_AGENT", "messageId": "m", "contextId": "c", "parts": [{"text": "ok"}]}
        envelope = {"jsonrpc": "2.0", "id": "ours", "result": {"message": message}}
        self.assertEqual(session_from_reply(envelope, "ours")["context_id"], "c")
        with self.assertRaises(ValueError):
            session_from_reply(envelope, "different")
        for result in ({}, {"task": {}}, {"message": {}}, {"message": message, "task": {}}):
            with self.assertRaises(ValueError):
                session_from_reply({**envelope, "result": result}, "ours")
        self.assertIsNone(price([{"id": [], "usd": "1", "status": "settled"}]))

    def test_wire_format_against_a_local_stub(self):
        seen = {}

        class Stub(BaseHTTPRequestHandler):
            def do_POST(self):
                seen["version"] = self.headers["A2A-Version"]
                seen["body"] = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                reply = {"jsonrpc": "2.0", "id": seen["body"]["id"], "result": {"task": {
                    "id": "t", "contextId": "c", "status": {"state": "TASK_STATE_COMPLETED"}}}}
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps(reply).encode())

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Stub)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        result = send_message(f"http://127.0.0.1:{server.server_port}/", "hello")
        self.assertEqual(result, {"context_id": "c", "task_id": "t", "state": "TASK_STATE_COMPLETED"})
        self.assertEqual((seen["version"], seen["body"]["method"]), ("1.0", "SendMessage"))
        self.assertEqual(seen["body"]["params"]["message"]["role"], "ROLE_USER")
        self.assertNotIn("contextId", seen["body"]["params"]["message"])


if __name__ == "__main__":
    unittest.main()
