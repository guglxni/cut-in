"""Call AgntID-protected tools through Nasiko's MCP gateway (CI-36).

Chain: agent → Nasiko MCP gateway → AgntID runtime → our tool server. Three gateway behaviours,
read at Nasiko f9ad869, decide how the agent talks to AgntID:

1. The gateway answers a JSON-RPC message without an `id` with nothing (`mcp-gateway/src/
   protocol.rs`), so the SDK's `agntid/task.open` notification never arrives. Tasks are opened and
   closed with the SDK's tool-call fallback, `agntid_task_open` / `agntid_task_close`.
2. The gateway lists a custom server's tools as `{connector_prefix}__{tool}`
   (`mcp-gateway/src/aggregator.rs`), so bare names are mapped to the listed ones here.
3. The gateway keeps one upstream MCP session per backend URL for every caller
   (`mcp-gateway/src/provider/generic.rs`). Each call therefore names its task in the
   `agntid_task_id` argument; register one connector (one URL) per agent so no other agent shares
   the AgntID session.

`call(name, arguments)` is any async MCP `tools/call`, e.g. a fastmcp client on the gateway URL
with the agent's `MCP_GATEWAY_TOKEN` ([`connect`]). Results are returned as the gateway sent them.
"""

import asyncio
import uuid
from contextlib import asynccontextmanager

TASK_OPEN, TASK_CLOSE = "agntid_task_open", "agntid_task_close"
TASK_ARGUMENT = "agntid_task_id"


class GatewayError(Exception):
    pass


def resolve(listed):
    """{bare name: listed name} for `prefix__name` tools; a bare name under two prefixes is refused,
    since the call could reach the wrong server."""
    names = {}
    for name in listed:
        bare = name.split("__", 1)[1] if "__" in name else name
        if names.setdefault(bare, name) != name:
            raise GatewayError(f"ambiguous_tool:{bare}")
    return names


class GatewayTools:
    def __init__(self, call, listed, *, connector=None):
        self.call = call
        listed = tuple(listed)
        if connector is not None:
            if not connector or "__" in connector:
                raise GatewayError("invalid_connector")
            listed = [name for name in listed if name.startswith(connector + "__")]
        names = resolve(listed)
        if TASK_OPEN not in names or TASK_CLOSE not in names:
            raise GatewayError("agntid_tools_not_listed")
        prefix = names[TASK_OPEN].removesuffix(TASK_OPEN)
        if names[TASK_CLOSE] != prefix + TASK_CLOSE:
            raise GatewayError("lifecycle_connector_mismatch")
        self.names = {bare: name for bare, name in names.items() if name == prefix + bare}
        self.active = {}

    def _owned(self, task_id):
        entry = self.active.get(task_id)
        if entry is None or entry[0] is not asyncio.current_task():
            raise GatewayError("inactive_or_foreign_task")
        return entry

    def _listed(self, bare):
        if bare not in self.names:
            raise GatewayError(f"tool_not_listed:{bare}")
        return self.names[bare]

    async def open_task(self, agent_id, user_id, prompt):
        """The SDK's `task_open_arguments`, sent as a tool call. Returns (task_id, reply)."""
        task_id = str(uuid.uuid4())
        arguments = {"task_id": task_id, "agent_id": agent_id.strip(), "user_id": user_id.strip(),
                     "prompt": prompt.strip()}
        reply = await self.call(self._listed(TASK_OPEN), arguments)
        if isinstance(reply, dict):
            payload = reply.get("structuredContent", reply)
            error = reply.get("isError", False)
        else:
            payload = getattr(reply, "structured_content", None)
            error = getattr(reply, "is_error", False)
        if error or not isinstance(payload, dict) or payload.get("ok") is not True:
            raise GatewayError("task_open_unconfirmed")
        intent = payload.get("intent")
        snapshot = intent.get("snapshot") if isinstance(intent, dict) else None
        prepared = (isinstance(intent, dict) and intent.get("prepared") is True
                    and isinstance(snapshot, dict) and snapshot.get("task_id") == task_id)
        self.active[task_id] = (asyncio.current_task(), prepared)
        return task_id, reply

    async def close_task(self, task_id):
        self._owned(task_id)
        del self.active[task_id]
        return await self.call(self._listed(TASK_CLOSE), {"task_id": task_id})

    async def call_tool(self, task_id, bare, arguments):
        if bare.startswith("agntid_") or TASK_ARGUMENT in arguments:
            raise GatewayError(f"reserved:{bare}")
        _, prepared = self._owned(task_id)
        if bare not in ("read_report", "evaluate_policy") and not prepared:
            raise GatewayError("intent_not_prepared")
        return await self.call(self._listed(bare), {**arguments, TASK_ARGUMENT: task_id})

    @asynccontextmanager
    async def task(self, agent_id, user_id, prompt):
        """Opens a task and always closes it. Yields (task_id, open reply)."""
        task_id, opened = await self.open_task(agent_id, user_id, prompt)
        try:
            yield task_id, opened
        finally:
            await self.close_task(task_id)


@asynccontextmanager
async def connect(url, token, *, connector):
    """A fastmcp client on the gateway's MCP URL, authenticated as the agent.
    shortcut: not yet run against a live gateway; verify the URL form and auth there (CI-36)."""
    from fastmcp import Client

    async with Client(url, auth=token) as client:
        listed = [tool.name for tool in await client.list_tools()]

        async def call(name, arguments):
            result = await client.call_tool(name, arguments)
            if name.endswith("__" + TASK_OPEN):
                from agntid import parse_task_open_details

                parsed = parse_task_open_details(result)
                return {"ok": parsed.ok and not getattr(result, "is_error", False),
                        "intent": {"prepared": parsed.intent_prepared, "snapshot":
                                   {"task_id": parsed.snapshot.task_id} if parsed.snapshot else None}}
            return result

        yield GatewayTools(call, listed, connector=connector)
