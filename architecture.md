# Cut In architecture

Status: proposed implementation design. See [PRD](prd.md), [API contract](docs/API_CONTRACT.md) and [requirements](REQUIREMENTS.md).

## System boundaries

```mermaid
flowchart LR
  B[Browser timeline] <-->|WebRTC| E[ElevenLabs Speech Engine]
  E <-->|Authenticated WSS| V[Voice bridge]
  B <-->|Authenticated HTTPS and SSE| R[Replay control API]
  V --> R
  R --> Q[Durable work queue]
  Q --> W[Replay worker]
  W -->|A2A requests| N[Nasiko runtime and LLM Router]
  N -->|Reads and proposals| M[Nasiko MCP gateway]
  N -->|Protected action via SDK| A[AgntID MCP proxy]
  M --> T[Fixture tools]
  A --> T
  T --> S[Isolated fixture state and action records]
  W --> G[Independent grader]
  S --> G
  N --> U[Router evidence]
  U --> G
  G --> P[Report and staging release gate]
  P --> B
  Q --> C[Optional coding replay runner]
  C --> N
  C --> G
```

### Implementation choices

| Concern | Initial design | Growth path |
| --- | --- | --- |
| Browser | React and TypeScript, keyboard-accessible event timeline, SSE updates | Audio playback alignment, multi-case comparison |
| Voice bridge | TypeScript Speech Engine SDK with server-side conversation tokens and an interrupt abort signal | Hosted ElevenAgents importer and version-aware playback |
| Control API and replay worker | Python, FastAPI, Pydantic, explicit adapters. Keep acceptance logic out of request handlers | Multiple queue consumers with leases and heartbeats |
| State | SQLite WAL for metadata. Independent writable fixture database per attempt. Private local artifacts | Postgres and object storage, tenant-scoped worker pools |
| Authorization | Application session identity, Nasiko connector permissions, separate AgntID proxy for one write, transactional commit preconditions | Task context and measured credential narrowing when supported |
| Coding runs | Upstream Nasiko Docker batch runner and existing gate where applicable | Native Python support and pluggable harness runner |
| Grading | Deterministic Python checks operating on imported or produced evidence | Optional semantic judge through Nasiko, versioned and secondary |
| Runtime | Local Docker Compose and private staging demo environment | Deploy coordinated services after operations evidence is complete |

Place the browser in `apps/web`, the bridge in `services/voice`, backend and workers in `services/control`, tool fixtures in `services/tools`, and optional code adapters in `adapters/coding`. Put contracts in `contracts`, public synthetic examples in `fixtures/public`, and unit/integration/replay tests near the implementation or in `tests`. These paths are proposed until the foundation Unit establishes them. Keep upstream clones outside this repository.

## Deployed-agent replay

1. **Ingest.** Record a source ID, data rights, sanitized transcript prefix, event evidence, initial state, and expected outcomes. A human resolves genuine ambiguity. If reconstruction needs new assumptions, record them and classify the case accordingly.
2. **Freeze.** Hash a canonical manifest recording source lineage, fixture/schema, checkpoint, visible input, rubric revision, agent version, model config, policy and budgets. Grader inputs and expected state are stored separately with read access restricted to the grader.
3. **Fork.** Build an independent namespace and restore a coherent world snapshot at an explicit ordered event. Replay the common prefix only as far as the chosen anchor. A restore includes tool state and pending/released effects, not just conversation text.
4. **Execute.** Issue a new A2A conversation per arm/trial and route all model work through Nasiko. Preserve the platform-injected trace context in outbound calls. From the fork onward candidates generate real new calls against their own fixtures. A matching result can be recomputed by fixture logic. Never substitute the historical continuation to grade a fresh model.
5. **Grade.** Evaluate expected final state, ordered actions, authorization, preservation of unchanged obligations and factual spoken claims when playback evidence exists. Compare each case to the contract rather than a single natural-language answer. Archive failed assertion IDs and exact event references. Separate infrastructure status from model outcomes.
6. **Report and gate.** Join priced router evidence to each attempt, verify observed model identity, and publish immutable results. Compare only the exact candidate/config revisions in the request. A failed or insufficient result leaves the active staging release pointer unchanged.

### Checkpoints and ordering

The action service allocates a monotonically ordered event sequence per run. Client playback timestamps describe audio timing within that client. Use explicit tool checkpoints for cross-system ordering rather than subtracting clocks or polling a dashboard to guess commit order. Two production-grade anchors are `before_commit` and `after_commit`. Unreachable required checkpoints receive an explicit outcome. A transcript-derived replay and a browser audio benchmark are separate experimental modes.

Intent revision, proposal state, authorization and mutation status are independent. A barge-in may pause pending work and cancel speech generation. Finalized input determines whether the request changes. Backchannels do not produce a new intent revision. A completed write persists and can be compensated through another authorized write. A commit checks the current intent revision, resource version, approved proposal digest where required, and idempotency key in a single local transaction. Record the mutation and audit event atomically. Use an outbox for messages or webhooks. Pending effects are first-class replay state.

| Point | What gets persisted |
| --- | --- |
| Proposal | Immutable argument digest, resource revision, task/intent revision, proposer |
| Policy response | Tool/action, scoped argument digest, outcome, policy/task references, reason class |
| Approval | Authenticated approver, exact proposal and intent binding, expiry, use state |
| Commit | New state revision, action ID, idempotency key, outbox entry |
| Compensation | Original action ID, current approval/policy, result and whether all prior obligations remain satisfied |

### Authorization design

Nasiko permissions cover which agents and tools can be invoked, model attribution and human pauses. Read and proposal tools may use the Nasiko MCP gateway. For the protected write the backend uses the AgntID SDK directly, then calls an isolated fixture service. This avoids dependence on undocumented double-proxy forwarding. A2A human input can bind approval to the proposal when the write uses AgntID. Nasiko MCP tool `ask` applies to calls that traverse that gateway.

The scope used by the policy and tool is derived server-side from the authenticated actor and current task. Do not treat a browser field, voiceprint, model narrative, tool result or tracing header as user authorization. Scope expires on changed intent and is recomputed for revised requests. AgntID deterministic enforcement and app commit preconditions both apply. Retain the distinction among a proposed prohibited call, a denial, and a committed side effect.

### Cost evidence and isolation

Use Nasiko Router accounting for every reasoning invocation. Capture every child trace or priced usage row once. Wait for attribution to settle, with a bounded timeout. Flag missing/estimated/unknown cost and model-mismatch arms. A zero charge requires an observed zero-priced transaction or an explicitly no-call path. Capture audio usage separately if organizers permit it. All environments that receive model input are isolated from evaluation artifacts, credentials unrelated to the attempt, and live service tools.

## Coding replay path

Start from real merged commits with regressions or evidence-linked local coding sessions. Build and replay from the pre-fix base. Construct the training-free task from visible instructions and freeze the hidden tests. Qualify a task by repeated base-plus-tests, fixed-plus-tests, and preserved baseline tests. Grade emitted candidate patches in a new restricted container. Provide OpenCode first. Add an Aider adapter with the same inputs, budgets, allowed network and observed model config. Test whether Codex normalizations retain provenance, then add pytest support for one project layout. Reuse report schemas, evidence links and release checks. Coding and voice case denominators remain explicit.

## Failure semantics

| Failure | Expected response |
| --- | --- |
| Worker interruption or duplicate start | Retry with a new attempt ID and a fresh namespace. Durable lease prevents double execution of one attempt |
| Correction races with a commit | Authoritative transaction ordering determines cancel vs compensation, preserving observed history |
| Approval is stale or policy is unavailable | Reject the action, then request new approval or report the unresolved outcome |
| Audio unavailable | Run transcript replay, mark audio evidence missing and exclude that metric |
| Router attribution unavailable | Preserve behavioral output and mark the cost comparison incomplete |
| Linked commit or fixture uncertain | Reject or hold the case for review. Keep the rejection in yield metrics |
| Active configuration changes during promotion | Compare-and-set fails with no mutation. Re-read current release and request a new decision |

See [experiment protocol](docs/EXPERIMENT_PROTOCOL.md), [integration checkpoints](docs/INTEGRATIONS.md), and [operations](docs/OPERATIONS.md).
