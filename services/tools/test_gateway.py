import asyncio
import importlib.util
import unittest

from services.tools.gateway import GatewayError, GatewayTools, resolve

LISTED = ["c9__agntid_task_open", "c9__agntid_task_close", "c9__read_report", "c9__stage_policy"]


class Gateway:
    """Records what reaches the gateway, the way Nasiko lists and names a custom server's tools."""

    def __init__(self):
        self.calls = []

    async def __call__(self, name, arguments):
        self.calls.append((name, dict(arguments)))
        return {"structuredContent": {"ok": True, "intent": {"prepared": True,
                "snapshot": {"task_id": arguments.get("task_id")}}}}


class GatewayToolsTest(unittest.TestCase):
    def test_tasks_open_and_close_by_tool_call_and_every_call_names_its_task(self):
        gateway = Gateway()
        tools = GatewayTools(gateway, LISTED)

        async def run():
            async with tools.task("agent", "user", " review only ") as (task_id, _):
                await tools.call_tool(task_id, "read_report", {})
            return task_id

        task_id = asyncio.run(run())
        names = [name for name, _ in gateway.calls]
        self.assertEqual(names, ["c9__agntid_task_open", "c9__read_report", "c9__agntid_task_close"])
        opened = gateway.calls[0][1]
        self.assertEqual(opened, {"task_id": task_id, "agent_id": "agent", "user_id": "user",
                                  "prompt": "review only"})
        self.assertEqual(gateway.calls[1][1], {"agntid_task_id": task_id})

    def test_a_task_is_closed_even_when_its_call_fails(self):
        gateway = Gateway()
        tools = GatewayTools(gateway, LISTED)

        async def run():
            async with tools.task("a", "u", "p") as (task_id, _):
                await tools.call_tool(task_id, "not_there", {})

        with self.assertRaises(GatewayError):
            asyncio.run(run())
        self.assertEqual(gateway.calls[-1][0], "c9__agntid_task_close")

    def test_concurrent_tasks_on_one_shared_session_keep_their_own_task_ids(self):
        gateway = Gateway()
        tools = GatewayTools(gateway, LISTED)

        async def agent(prompt):
            async with tools.task("a", "u", prompt) as (task_id, _):
                await asyncio.sleep(0)
                await tools.call_tool(task_id, "stage_policy", {"expected_revision": 0})
                return task_id

        async def both():
            return await asyncio.gather(agent("review"), agent("stage"))

        first, second = asyncio.run(both())
        self.assertNotEqual(first, second)
        staged = [args["agntid_task_id"] for name, args in gateway.calls if name == "c9__stage_policy"]
        self.assertCountEqual(staged, [first, second])

    def test_refuses_what_would_bypass_or_misroute_the_check(self):
        tools = GatewayTools(Gateway(), LISTED)
        for bare, arguments in (("agntid_task_close", {}), ("read_report", {"agntid_task_id": "x"})):
            with self.assertRaises(GatewayError):
                asyncio.run(tools.call_tool("t", bare, arguments))
        with self.assertRaises(GatewayError):
            GatewayTools(Gateway(), ["c9__read_report"])
        with self.assertRaises(GatewayError):
            resolve(["a__read_report", "b__read_report"])
        self.assertEqual(resolve(["read_report"]), {"read_report": "read_report"})

    def test_connector_task_and_prepared_snapshot_are_bound_before_dispatch(self):
        async def run():
            gateway = Gateway()
            tools = GatewayTools(gateway, LISTED + ["other__write"], connector="c9")
            async with tools.task("a", "u", "review") as (tid, _):
                with self.assertRaisesRegex(GatewayError, "tool_not_listed"):
                    await tools.call_tool(tid, "write", {})
                with self.assertRaisesRegex(GatewayError, "foreign_task"):
                    await asyncio.create_task(tools.call_tool(tid, "stage_policy", {}))
            with self.assertRaisesRegex(GatewayError, "inactive"):
                await tools.call_tool(tid, "stage_policy", {})
            for reply in ({"ok": False}, {"ok": True, "intent": {"prepared": True, "snapshot": {"task_id": "other"}}}):
                calls = []
                async def send(name, arguments):
                    calls.append(name)
                    return reply
                isolated = GatewayTools(send, LISTED)
                with self.assertRaises(GatewayError):
                    async with isolated.task("a", "u", "review") as (tid, _):
                        await isolated.call_tool(tid, "stage_policy", {})
                self.assertNotIn("c9__stage_policy", calls)
        asyncio.run(run())

    @unittest.skipUnless(importlib.util.find_spec("agntid"), "agntid SDK not installed")
    def test_task_open_arguments_match_the_sdk(self):
        from agntid.task import task_open_arguments

        gateway = Gateway()
        task_id, _ = asyncio.run(GatewayTools(gateway, LISTED).open_task("a", "u", "p"))
        self.assertEqual(gateway.calls[0][1], task_open_arguments(task_id, "a", "u", "p"))


if __name__ == "__main__":
    unittest.main()
