"""The policy runtime is faked: this shows our bookkeeping, not AgntID enforcement."""

import asyncio
import contextlib
import importlib.util
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from services.control.gate import Refused, Staging
from services.control.test_gate import POLICY, report
from services.tools.intent_scenario import run_scenario
from services.tools.release_review import FIXTURE_TARGET, ReviewService, build_server

HAS_SDK = all(importlib.util.find_spec(m) for m in ("agntid", "fastmcp"))
FIXTURE_POLICY = {**POLICY, "target": FIXTURE_TARGET}


def service(case):
    directory = tempfile.TemporaryDirectory()
    case.addCleanup(directory.cleanup)
    store = Staging(Path(directory.name) / "s.db", ["release-agent"])
    case.addCleanup(store.close)
    return ReviewService(store, store.freeze(FIXTURE_POLICY), report(FIXTURE_POLICY), "release-agent")


class Client:
    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False


class FakeRuntime:
    """mode: `intent` denies writes in review tasks; `static` allows everything."""

    def __init__(self, target, mode="intent", prepared=True, outage=False):
        self.service, self.mode, self.prepared, self.outage = target, mode, prepared, outage
        self.prompt, self.calls = "", []

    async def get_tools_list(self, client):
        if self.outage:
            raise ConnectionError
        return [SimpleNamespace(name=n) for n in ("read_report", "evaluate_policy", "stage_policy")]

    def wrap_client(self, client):
        return self

    def create_task(self, agent, user, prompt):
        self.prompt = prompt
        return f"task{len(self.calls)}"

    @contextlib.asynccontextmanager
    async def task_context(self, client, task_id):
        yield

    async def send_task_open_details(self, *args):
        return SimpleNamespace(ok=True, reason="", intent_prepared=self.prepared)

    def filter_tools_for_task(self, tools, opened):
        return [t for t in tools if t.name != "stage_policy" or self.prompt.startswith("Stage")]

    def set_task_id(self, task_id):
        pass

    async def call_tool_async(self, name, arguments):
        self.calls.append(name)
        if self.mode == "intent" and name == "stage_policy" and not self.prompt.startswith("Stage"):
            return SimpleNamespace(denied=True, message="outside task intent")
        return {"structuredContent": getattr(self.service, name)(**arguments)}


class ScenarioTest(unittest.TestCase):
    def run_with(self, **options):
        target = service(self)
        runtime = FakeRuntime(target, **options)
        result = asyncio.run(run_scenario(Client, target, agent_id="a", user_id="u", sdk=runtime))
        return target, runtime, result, {row["row"]: row for row in result["rows"]}

    def test_only_the_authorized_task_moves_the_pointer_and_layers_are_attributed(self):
        target, runtime, result, rows = self.run_with()
        self.assertEqual(result["conclusion"], "intent_enforcement_observed")
        self.assertEqual(target.pointer()["revision"], 1)
        self.assertEqual((rows["review_write"]["layer"], rows["review_write"]["shortlisted"]),
                         ("runtime", False))
        self.assertEqual(runtime.calls.count("stage_policy"), 4)
        self.assertEqual((rows["stale_after_write"]["layer"], rows["stale_after_write"]["detail"]),
                         ("fixture", "already_promoted"))
        self.assertEqual([r["row"] for r in result["rows"]
                          if r["pointer_before"] != r["pointer_after"]], ["authorized_write"])

    def test_static_authorization_is_not_reported_as_intent_enforcement(self):
        target, _, result, rows = self.run_with(mode="static")
        self.assertTrue(result["conclusion"].startswith("not_established"))
        # the write the runtime should have stopped did happen, and the record shows it
        self.assertEqual(rows["review_write"]["outcome"], "allowed")
        self.assertNotEqual(rows["review_write"]["pointer_before"],
                            rows["review_write"]["pointer_after"])

    def test_unprepared_intent_and_outage_make_no_claim(self):
        target, runtime, result, rows = self.run_with(mode="static", prepared=False)
        self.assertIn("intent preparation", result["conclusion"])
        self.assertNotIn("stage_policy", runtime.calls)
        self.assertEqual(target.pointer()["revision"], 0)
        self.assertEqual(rows["authorized_write"]["detail"], "intent_not_prepared")
        target, runtime, result, _ = self.run_with(outage=True)
        self.assertIn("did not reach", result["conclusion"])
        self.assertEqual((runtime.calls, target.pointer()["revision"]), ([], 0))

    def test_service_refuses_non_fixture_targets_and_unauthorized_stage(self):
        store = service(self).staging
        with self.assertRaises(Refused):
            ReviewService(store, store.freeze(POLICY), report(), "release-agent")
        stranger = service(self)
        foreign_digest = stranger.staging.freeze(POLICY)
        foreign = stranger.staging.evaluate(foreign_digest, report())["evaluation_id"]
        self.assertEqual(stranger.stage_policy(foreign, 0)["reason"], "foreign_evaluation")
        self.assertEqual(stranger.staging.active(POLICY["target"])["revision"], 0)
        stranger.actor = "someone-else"
        evaluation = stranger.evaluate_policy()["evaluation_id"]
        self.assertEqual(stranger.stage_policy(evaluation, 0),
                         {"status": "refused", "reason": "unauthorized"})

    @unittest.skipUnless(HAS_SDK, "agntid-sdk and fastmcp not installed")
    def test_real_sdk_without_a_runtime_makes_no_claim(self):
        import agntid
        from fastmcp import Client as MCPClient

        target = service(self)
        server = build_server(target)
        result = asyncio.run(run_scenario(lambda: MCPClient(server), target,
                                          agent_id="a", user_id="u", sdk=agntid))
        self.assertTrue(result["conclusion"].startswith("not_established"), result)
        self.assertEqual(target.pointer()["revision"], 0)

    @unittest.skipUnless(HAS_SDK, "agntid-sdk and fastmcp not installed")
    def test_real_sdk_wrapper_envelope(self):
        import agntid
        from fastmcp import Client as MCPClient

        target = service(self)

        async def call():
            async with MCPClient(build_server(target)) as client:
                wrapped = agntid.wrap_client(client)
                wrapped.set_task_id("t1")
                return await wrapped.call_tool_async("read_report", {})

        self.assertEqual(asyncio.run(call())["structuredContent"]["status"], "ok")


if __name__ == "__main__":
    unittest.main()
