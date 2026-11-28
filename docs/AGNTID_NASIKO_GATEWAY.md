# AgntID behind Nasiko's MCP gateway

How a Nasiko agent reaches our AgntID-protected release-review tools (CI-36, #61). AgntID is required on this path: it checks every tool call against the task's intent, and Nasiko attributes the call.

```
Nasiko agent ──MCP──▶ Nasiko MCP gateway ──Streamable HTTP──▶ AgntID runtime ──▶ release_review tool server (loopback)
   MCP_GATEWAY_TOKEN       custom connector (one per agent)      intent policy         services/tools/release_review.py
```

## Three gateway behaviours and how we handle them

All three are read from Nasiko `f9ad869`.

| Behaviour | Where | Consequence | Handling |
| --- | --- | --- | --- |
| A JSON-RPC message without an `id` gets no reply and goes nowhere | `mcp-gateway/src/protocol.rs` (`handle`: `let Some(req_id) = body.get("id") … else return None`) | The SDK's `agntid/task.open` and `agntid/task.close` notifications never reach AgntID | Open and close tasks with the SDK's tool-call fallback, `agntid_task_open` / `agntid_task_close` (`services/tools/gateway.py`) |
| A custom server's tools are listed as `{connector_prefix}__{tool}` | `mcp-gateway/src/aggregator.rs` | The agent sees `c…__agntid_task_open`, not the name the SDK expects | `gateway.resolve` maps bare names to the listed ones and refuses a bare name listed under two connectors |
| One upstream `Mcp-Session-Id` per backend URL, shared by every caller on the node | `mcp-gateway/src/provider/generic.rs` | Anything AgntID keeps per session would be shared between agents | Every call names its task in `agntid_task_id`. Register **one connector (one URL) per agent**. The concurrency test shows two tasks on one session keep their own ids |

## Setup

1. Run `release_review.build_server(service)` on loopback, then start the AgntID runtime in front of it with the invite's policy. AgntID is not on PyPI: install the pinned SDK with `pip install "git+https://github.com/AGNTID-AI/agntid-python.git@69556717061960ca610051076f341288412ee50d"`.
2. In Nasiko, register the AgntID runtime's URL as a **custom MCP connector** (`provider_type: mcp_server`, Streamable HTTP). Keep it owner-scoped and shared only with the reviewer agent.
3. In the connector's tool permissions, set `stage_policy` (and `propose_model_switch`, CI-37) to **requires approval**. A person then approves in Nasiko before AgntID and the fixture's own digest and revision checks run.
4. In the agent, `async with gateway.connect(MCP_GATEWAY_CONNECT_URL or gateway URL, MCP_GATEWAY_TOKEN, connector=reviewer_connector_prefix) as tools:` then `async with tools.task(agent_id, user_id, prompt) as (task_id, opened):` and `await tools.call_tool(task_id, "read_report", {})`.

The layers, in the order they decide: Nasiko permissions and approval → AgntID intent → the fixture's own digest, revision and authorized-actor checks. Record which layer denied each call (see `intent_scenario.py`).

## Not verified yet

- No live gateway or AgntID runtime has been exercised. `gateway.connect` is untested against a real gateway, so check its URL form and auth there first.
- Whether AgntID keeps per-session state beyond the task id is unknown. That's why there is one connector per agent.
- Nasiko's approval pause, as AgntID sees it, needs a live run.

Never put bearer tokens in model context, prompts or logs. The fixture pointer is synthetic, and no cloud, repository or model-release credential is anywhere on this path.

The client binds tool discovery to the configured reviewer connector and each open task to its creating coroutine. Writes require a prepared intent snapshot for the same task. Client-side refusals are distinct from decisions returned by a deployed AgntID runtime.
