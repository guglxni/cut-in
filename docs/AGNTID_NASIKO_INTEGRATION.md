# Nasiko and AgntID release-review integration

**Carry the evidence into the next task. Issue authority for that task separately.** Cut In's replay can show that a model or handoff policy works. A deployed text reviewer uses the measured report to advise an operator. The reviewer can change a synthetic staging pointer only when its current task, runtime decision, operator approval and exact fixture revision all permit the operation.

The Nasiko coding experiment remains the core submission. Its OpenCode workers keep their Router-only model network and isolated grader. This integration runs after evidence is frozen, in a separate deployed-agent cohort, with dedicated synthetic state. Its review costs and authorization outcomes stay out of Python replay metrics. [Handoff design](PATCH_HANDOFF.md) · [AgntID attendee track](AGNTID_TRACK.md)

## What the implementation can prove

| Capability and source | Use in Cut In | Required observation |
| --- | --- | --- |
| Nasiko deployed A2A ingress and agent grants | Deploy a pinned release reviewer. Use the workspace's authenticated orchestrator route and create a fresh context for each independent case. Record agent and config versions. | Actual agent response and A2A task/context IDs. An ungranted fixture agent remains unavailable. |
| Nasiko Router and trace propagation | Forward the actual inbound W3C `traceparent` and use workspace-provided scoped credentials. Record effective model and settled reviewer reasoning rows. | Router records match the actual flow and reviewer. Incomplete or unexpected attribution stays unavailable. |
| Nasiko MCP gateway, grants and per-tool stances | Register a narrow read connector for report and evaluation tools. Grant only the intended reviewer and actor. Observe gateway reads and connector-scoped blocks. | Evidence for a reachable approved read and a separate, blocked connector action. Record whether gateway `tools/list` is filtered or uses its search mode. |
| Nasiko A2A human input | Pause the staging proposal with `INPUT_REQUIRED`. Resume using the stored task and context IDs after the app verifies the authenticated operator response. | Actual pause/resume and durable approval for the exact proposal. A2A state and model text never mint approval. |
| AgntID task and MCP execution | Create and open a fresh task from trusted user/agent identity and canonical purpose. Use the typed intent snapshot and execute the protected call through its wrapped MCP client. | A real open, intent preparation where enabled, task shortlist, typed runtime decision and closed task. Tool discovery and execution are distinct observations. |
| AgntID deliberate action scope and audit | Keep static policy and tool surface fixed while varying task purpose. Use the exact parameter digest and provider audit reference when present. Keep tool arguments typed and limited to the fixture. | Same actor/agent/tool/arguments across two independent equivalent snapshots. A runtime denial in one context and observed runtime allow in the other. |
| AgntID delegated context and action lifecycle | If supported, open a bounded read-only verifier child, tag its calls with the delegation and root task IDs, and record action transitions and child closure. | Child read succeeds. Parent staging authorization does not permit a child write. Capture runtime decisions and child/audit IDs if supplied. |
| AgntID runtime review and credential narrowing | If the organizer profile supports them, capture typed review states and test narrowed authority against synthetic resources. | Review pauses the action until independently approved, denied or expired. Broker proof requires verifiable issuer, resource/action and expiry metadata, never a credential value. |

SDK source supports task context, task-open intent, wrapper injection, delegation lifecycle, action updates, typed decisions and review metadata. Runtime intent, delegation enforcement, review resolution and credential issuance depend on the deployed profile. Keep each reported feature at its observed level. [SDK API and examples](https://github.com/AGNTID-AI/agntid-python/tree/69556717061960ca610051076f341288412ee50d) · [Typed decisions](https://github.com/AGNTID-AI/agntid-python/blob/69556717061960ca610051076f341288412ee50d/src/agntid/decision.py) · [AgntID runtime product](https://agntid.ai/product)

### Observed MCP capability inventory

A read-only inspection of the configured localhost MCP on November 28, 2026 returned **AgntID Customer-Hosted Runtime (ACHR) 2.0.0**, MCP protocol `2025-11-25` and seven advertised tools in one page. The inventory included `agntid_task_open`, `agntid_task_close`, `agntid_delegation_open`, `agntid_delegation_close`, `agntid_action_update`, plus demo ticket and calendar read tools. The published task schema accepts `execution_context`. Delegation declares `tool_allowlist`, `approval` and parent/acting identity fields. Action updates declare `condition_status`, `delegation_id` and acting-agent attribution. These match the pinned SDK's transport shape and confirm a reachable runtime. The fields describe protocol support. They alone establish neither the policy setting nor how the runtime enforces a supplied scope.

The returned business-tool catalog did not include a Cut In release connector. The probe performed MCP initialization and tool listing without tool invocations. Intent preparation, enforced delegation, approval, broker scope and Cut In state effects still need the capability preflight and protected fixture tests below.

## Routing and trusted context

1. The operator authenticates to Cut In and chooses a registered reviewer and an allowed synthetic report. The trusted server binds project, actor, reviewer, action, resource, handoff policy digest, report/evidence digest and expected pointer revision. Store an operation ID before allowing tools.
2. Dispatch the text task through Nasiko A2A. Starting a separate experiment row creates a separate context. Resuming a pending approval uses its existing task and context only. Propagate the platform's trace context to Router calls and eligible gateway reads. Authorize actor and flow using the documented credentials and server lookup, since identifiers and model outputs cannot authenticate a request.
3. Use Nasiko MCP for permitted report reads. The authoritative staging write takes one specific route through an AgntID-protected MCP connection. The deployed reviewer reaches it through the trusted adapter. The direct fixture tool stays on private infrastructure with a bound machine identity or private service boundary. Browser, model and generic connector clients cannot reach a raw write endpoint. If the combined route is ever changed to forward writes through both proxies, first verify identity propagation, request schema, denial and approval semantics with actual protected calls.
4. Before the protected action, open the AgntID task. With the pinned SDK use `AgntidMCPClient`, `get_tools_list`, `create_task`, `task_context`, `send_task_open_details`, `filter_tools_for_task` and `wrap_client`. Give the model only the allowed advertised surface. Execute real calls with the wrapper's `call_tool_async`. Use a fresh wrapper and its own task binding for each independent run. Close tasks on success or failure and close optional child delegations before parents.
5. When staging is requested, the app persists an exact proposal, pauses for Nasiko A2A human input and binds an authenticated approval to that proposal. Revalidate expiry, actor, destination, args and evidence at resume. Then make the AgntID-protected action under the authorized staging purpose. If the runtime itself requires review, wait for the approved integration's verified resolution and respect separate denial and expiry states. The SDK's typed review envelope carries status and identifiers. It does not prove a review was resolved correctly.
6. The fixture applies an atomic compare-and-set only after checking authorization context, evidence digest, approval scope/expiry, revision, idempotency and the synthetic target. Read state via an independent fixture observer. A trusted tool success receipt and committed revision are necessary to claim a write. Keep runtime timeout, shortlisting, operator refusal, runtime denial, fixture rejection and successful mutation distinct.

[Native A2A protocol, including task resumption](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/docs/A2A_PROTOCOL.md) · [Nasiko MCP gateway](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/docs/MCP_GATEWAY_DESIGN.md) · [Nasiko Router attribution](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/docs/TOKEN_ATTRIBUTION.md)

```mermaid
sequenceDiagram
    participant O as Operator
    participant N as Nasiko A2A reviewer
    participant A as AgntID task and MCP proxy
    participant F as Cut In fixture
    O->>N: Review frozen handoff report
    N->>N: Nasiko MCP reads and Router-priced reasoning
    O->>N: Request exact synthetic staging action
    N-->>O: INPUT_REQUIRED with proposal reference
    O->>N: Approve through trusted server
    N->>A: Start authorized task and invoke exact protected write
    alt Runtime permits
        A->>F: Invoke scoped fixture tool
        F-->>A: Compare-and-set receipt or fixture refusal
    else Runtime denies or requires review
        A-->>N: Typed runtime outcome
    end
    N-->>O: Redacted joined evidence and observed fixture revision
```

### Approval semantics

Nasiko gateway `ask` applies to calls that traverse the Nasiko MCP gateway. The protected write here uses AgntID MCP and therefore uses a Nasiko A2A pause for the app's authenticated operator approval. An AgntID `review_required` status is an independent runtime state. A resolved review can be correlated with the app approval by the exact tool, arguments and verified identifiers. Neither receipt substitutes for the other gate. Use pending, denied, expired and unknown outcomes to hold the fixture pointer. Sign or verify app approval out of band with the authenticated server.

If the AgntID invite includes delegated context, map a Nasiko reviewer-to-verifier call to a child `DelegationContext` with parent, acting principal, delegated purpose, artifact and a read-only tool allowlist. The verifier gets an approved report reference, no raw prompt or parent approval. Use `send_delegation_open`, the wrapper with the child ID, `send_action_update` where available, and `send_delegation_close`. Test actual child-scope enforcement before counting this as supported. One reviewer plus a logical SDK child does not establish that an independent second Nasiko agent was deployed. [SDK task lifecycle](https://github.com/AGNTID-AI/agntid-python/blob/69556717061960ca610051076f341288412ee50d/src/agntid/task.py) · [Delegation and approval context](https://github.com/AGNTID-AI/agntid-python/blob/69556717061960ca610051076f341288412ee50d/src/agntid/context.py) · [Framework example](https://github.com/AGNTID-AI/agntid-python/blob/69556717061960ca610051076f341288412ee50d/examples/langchain-deepagents/docs/architecture.md)

## Evidence contract

Build one append-only record per operation (and, if relevant, per invocation). A trusted adapter records IDs before dispatch and correlates actual responses or explicitly missing evidence. Never derive a provider receipt from an assistant message.

| Record | Minimum evidence |
| --- | --- |
| Identity and intent | Operation, actor, agent and task/context references. Trusted purpose, app operation, fixture namespace and canonical argument digest. |
| Nasiko | A2A task/context, actual flow trace, deployed agent and model config/effective model, Router trace/price rows and gateway or authenticated operator approval reference when applicable. |
| AgntID | Runtime, policy/profile version where available, task open/close, intent prepared state, shortlist, tool/decision outcome, denial step, correlation/review/child reference if returned. |
| Fixture | Exact proposal binding, prior and next revisions, idempotency key reference, observed committed action or explicit no mutation. |
| Experiment | Evidence source (actual, synthetic, unavailable), case type, guard stage, observed versus expected outcome, version, scope and elapsed time. |

The public wrapper strips platform fields from tool output. Source actual allow/audit details through the runtime's authorized audit view or a documented trusted adapter, and keep raw metadata away from the model. Parse typed denial/review detail at the invocation boundary where supported. The pinned `get_last_denial` storage is thread-local, not specific to an asyncio task. Preserve per-call correlation or serialize the initial smoke. Persist only allowlisted facts and absent fields. A plain execution success, shortlist result or raw tool exception is insufficient to prove an enforcement mechanism. [Wrapper and stripping implementation](https://github.com/AGNTID-AI/agntid-python/blob/69556717061960ca610051076f341288412ee50d/src/agntid/mcp_wrapper.py) · [Denial implementation](https://github.com/AGNTID-AI/agntid-python/blob/69556717061960ca610051076f341288412ee50d/src/agntid/denial.py)

Keep adapter-reported action updates distinct from policy-engine decisions and fixture receipts. In particular, a client-reported action status can describe what the workflow attempted. The independent observer establishes whether a state change happened. For an intent-required mutation, hold on failed or unprepared task open and on missing or unavailable execution authority.

## Verification in the organizer environment

1. **Capability preflight.** Record SDK pin, protected endpoint, deployed runtime/profile, intended agent ID and supported tool, audit, intent, review, delegation and credential features. Use server-side secrets. Confirm all model invocations in the Nasiko submission are routed. The public AgntID Compose notes an optional portal-selected OpenAI credential for intent protection. Confirm that classifier's configured provider path separately. Classifier calls with unverified Router attribution stay outside the Nasiko submission, and this dual-platform optional exercise keeps its own cost record.
2. **Controlled intent pair.** Seed independent fixture snapshots with matching logical policy, evidence, approved scope and starting revision. Use the same reviewer, actor, profile, tool and logical arguments. Change only the trusted task purpose. Record both intent preparations and actual protected tool results. The scripted negative check is limited to the agreed synthetic fixture. An agent naturally declining to propose a write is a different observation.
3. **End-to-end review flow.** Use Nasiko to read the measured report, obtain advice with evidence and then demonstrate a separately authorized staging request. Show pause and current approval. Record the AgntID decision and independently verify the fixture's state. Repeat with stale revision and mismatched binding. Compare tool outcomes under fixed inputs, including the same expected revision across the two independent intent-pair snapshots.
4. **Scope controls.** Check missing or closed task, unavailable runtime, unprepared intent and rejected/expired review when enabled. If enabled, verify child delegation can read only the scoped report. Apply allow and reject controls to a synthetic resource for runtime credential narrowing. Capture issuer/scope/expiry metadata only where the workspace exposes it. Production resources and real writes remain out of scope.
5. **Report the outcome.** Show exact expected and observed decisions, the layer that stopped the call, and before/after revision. Run an observed loss or disagreement if available. Claim a feature only when its test reaches the intended enforcement layer. Keep optional tests with unavailable evidence separate from the valid intent pair. Compare authorization outcomes and observed false refusal/allow counts separately from model grades and spend.

First implementation target is one real Nasiko reviewer, one report connector, one AgntID-protected fixture write, one bounded operator approval and one correlated pair. Delegation, action updates, runtime review and credential narrowing are separate capability probes. There is no need to add MSK, AgentCore, extra LLM frameworks or a second external platform to test the supported SDK mechanisms.

## Current repository evidence

[Merged PR #43](https://github.com/guglxni/cut-in/pull/43) has the synthetic review/commit fixture and tests for fake intent, static policy, preparation failure and outage. All six tests passed from an isolated archive with the pinned SDK, including the real SDK wrapper envelope and the loopback fixture without an AgntID proxy. [Merged PR #44](https://github.com/guglxni/cut-in/pull/44) has an A2A pair/client and synthetic outcome grader. Both units still require live runtime verification. Use their tests and adapters as starting points and label their evidence accordingly. CI-12 owns the AgntID boundary. CI-13 owns actual A2A pairing and joined receipts. CI-23 owns authentic optional source and the separately reported cohort. [Live Unit index](../planning/README.md)
