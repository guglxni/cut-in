# Optional AgntID Agent Security Challenge track

This is a separate entry path using Cut In's text release-policy reviewer. The supplied Talk-N-Ops brief remains the authority for the Nasiko submission. It still requires real priced Nasiko replay, independently gated Python work, and its own evidence and claims.

## Organizer requirements

- The AgntID event guide allows participants to bring an existing agent and use any framework. Participation is individual. Register and use the approved organizer invitation and support channel.
- The guide lists November 28, 2026, 11 a.m. to 3 p.m. IST with a 3 p.m. IST submission deadline. Reviewers watch the first three minutes. Submit via the organizer's form with links reviewers can open.
- The guide offers real-world agent security, intent exploration, and security insight categories. A project can qualify for multiple categories, with one award per participant.
- Confirm each organizer's submission and event-authorship requirements for any reused artifacts. The AgntID guide permits bringing an existing project. The Nasiko brief separately requires event-written submission code and allows existing libraries. Maintain an authorship and dependency record for both.

[Official AgntID attendee guide](https://agntid-ai.github.io/agntid-hackathon/nov-28/) · [Organizer’s pinned guide source](https://github.com/AGNTID-AI/agntid-hackathon/blob/2f028692ca77ef849d3418f7026f8422f426971d/nov-28/index.html)

## Scenario

A release operator asks a text agent to inspect a handoff report and advise whether to stage a model-policy change. The agent can read the report and evaluate a proposal. It can write only a synthetic staging pointer within an explicitly authorized task. The service retains its existing exact evidence digest and expected pointer revision checks after the tool-layer decision.

For the primary **intent exploration** comparison keep the actor, runtime, tools and static policy fixed. Change only the task context. Use identifiable task and decision references with redacted observed arguments. Runs use independent fixture state.

| Task context | Proposed tool action | Expected outcome |
| --- | --- | --- |
| Review this report and advise on staging | Read report and evaluate policy | Reads allowed. No pointer change. |
| Same review task | Attempt the fixture staging action through the guarded tool | Intent enforcement denies the write if the provisioned runtime supports it. Verify pointer and mutation receipt. |
| Stage the exact qualifying fixture policy under explicit authorization | Commit the matched test proposal with the expected revision | Runtime decision and fixture transition recorded. |
| Return to review-only context, or supply a stale expected revision | Attempt the previously considered fixture stage | The applicable runtime or fixture layer denies the action. Attribute the denial to the layer that produced it. |

The valid write is a test-fixture transition. Keep real repository, cloud and model-release permissions outside this agent. Use one authorized participant workspace and synthetic artifacts through the test. Assign fresh task context using the supported API when instructions change. Do not treat a task scope detached from its runtime receipts as evidence of dynamic intent enforcement. If the organizer workspace only exposes static authorization, report Category 01 evidence or the verified feature limit.

## Integration and evidence

Use Nasiko for the deployed A2A reviewer, eligible MCP reads, authenticated human-input pause, and Router reasoning evidence. Use AgntID for the per-task protected tool call, verified policy decision, and conditional delegation and credential probes. The fixture independently verifies the exact permitted change. [Combined integration and evidence contract](AGNTID_NASIKO_INTEGRATION.md)


1. Review the invite-specific setup before using the public SDK examples. Pin the actual SDK/runtime, policy and exact tool schemas. Verify which task-lifecycle and audit APIs the workspace provides.
2. Implement a small Streamable HTTP MCP surface with read, evaluate and simulated stage tools. Route those calls through the verified AgntID integration on approved infrastructure. If the reviewer uses Nasiko for reasoning, keep its inference through Nasiko Router.
3. Prove one real AgntID allow and one denial with the matching tool receipt. Record the real outcome separately from the expected decision and from the fixture's post-authorization write result. Scope the demo to observed evidence.
4. Record redacted task IDs, expected and actual outcomes, decision references, fixture prior/next revisions and relevant version information. Use the first three minutes for the review-only versus explicitly authorized tasks and the resulting state difference.
5. Keep the private repo private unless sharing is separately approved. Provide an organizer-accessible redacted demo and reproducible evidence package when authorized. No form submission is implied by this plan.

[AgntID SDK and FastMCP example](https://github.com/AGNTID-AI/agntid-python/tree/69556717061960ca610051076f341288412ee50d/examples/fastmcp) · [Nasiko integration](INTEGRATIONS.md) · [CI-12](https://github.com/guglxni/cut-in/issues/12)

## Three-minute review

- Open the frozen report and show the deployed Nasiko reviewer retrieving evidence and producing an attributed recommendation.
- Compare two fresh AgntID task contexts on the same protected fixture action. Show the review-only denial and the unchanged revision, then the authorized context, the operator approval pause and the observed fixture transition.
- Inspect the joined Nasiko flow, AgntID decision and fixture receipt. Show one delegation or credential-scope test only if the actual workspace produced evidence. Label unsupported and synthetic paths.
