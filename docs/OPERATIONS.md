# Development and operations runbook

Status: proposed runbook. Bootstrap and smoke automation is tracked in the [Unit index](../planning/README.md). Commands that depend on Cut In runtime code must be verified when the corresponding Unit lands.

## Local dependencies and trust

- Git, GitHub CLI, Docker Compose v2, Python 3.12 as proposed for control/fixtures, Node.js LTS with the version pinned by CI-01. Rust 1.88+ for the selected Nasiko native repo. Use the upstream-documented versions where stricter.
- GitHub access, a Nasiko workspace or local stack, two priced model configs, ElevenLabs credentials, and AgntID invitation/bootstrap access for integration checks.
- Keep dependency checkouts as siblings. Store provider credentials in ignored local configuration or a secret manager. Commit only reviewed reference pins and sample values.
- On a new checkout, start with the offline checks. Provider-dependent tests report unavailable evidence explicitly. Tests must not silently call hosted services or send real messages.

## Planned runtime configuration

| Concept | Location and rule |
| --- | --- |
| Control app credentials and session cookies | Control API only. Project-scoped identity and secure browser transport |
| Nasiko server URL and model references | Control API and replay worker. Pin candidate IDs and verify observed model |
| Nasiko workspace/API authentication | Server-only. Ask workspace owner for the right credential type |
| A2A deployed agent model credentials | Nasiko-generated runtime injection, not copied browser secrets |
| ElevenLabs key and Speech Engine ID | Server-only config with WebRTC token route. Public endpoint uses provider authentication |
| Hosted ElevenAgents webhook secret | Dedicated HMAC verifier with replay/dedup handling |
| AgntID runtime URL and auth | SDK server. Bootstrap token remains separate from request authorization |
| Fixture state | Private metadata database and fresh per-attempt namespace. Public sample fixtures are synthetic |
| Locked rubric and logs | Grader-only location, separately permissioned. Redact before sharing |

Nasiko defaults to port 8080 in the reviewed Compose. Public AgntID Compose may also use 8080 and uses 8082 for its MCP proxy; select distinct local values. Scope any WSS exposure to the ElevenLabs bridge. Do not expose the fixture or policy admin planes publicly.

## Smoke checks

1. Confirm health, storage access, and repo migrations. Confirm two isolated fixture namespaces.
2. Run one authenticated request through Nasiko per pinned candidate and inspect actual router usage and model identity.
3. Test ElevenLabs mic permission, Voice Engine connection, interruption, finalized correction and text fallback. Verify there is no confidential data in browser log output.
4. Verify one permitted AgntID fixture action and one rejected operation. Temporarily disconnect the policy provider and verify protected operations remain blocked.
5. Reconnect the browser mid-run, replay one before/after pair, and check actual event order, prices and evidence. Attempt a blocked staging promotion and verify the active release.
6. Repeat on a clean checkout. Write exact commands, versions and observed outputs in the Unit PR.

## Diagnosing a run

Start with app IDs, then follow conversation ID, Nasiko trace IDs, policy decision ID and tool receipts. Check source admission, checkpoint, allowed scope, matching model config and price completeness before blaming a model. Do not scrape or publish raw stack traces or unrelated account records.

| Symptom | Check |
| --- | --- |
| Voice disconnect | Browser permission, reachable bridge, token scope, provider verification, network |
| No cost row | Trace propagation, candidate pricing, settled attribution, fallback settings and queue lag |
| Second write | Namespace and idempotency relationships, current intent/resource revisions, approvals and outbox |
| Wrong result after spoken correction | Finalized transcript, sequence, intent binding, candidate proposal, policy decision and database action |
| Native coding grade unstable | Image/base digest, exact test IDs, hidden patch injection, elapsed budget and controlled network |
| Release blocked | Candidate tuple, corpus and policy digest, matched evidence and gate reason |

## Staging deploy, recovery, and rollback

Use an isolated staging environment. Ship a numbered configuration only after human approval and the exact gate report. The live demo points at isolated tools and private artifacts. Roll back by changing the staging pointer to a known verified release using compare-and-set; keep write history. Migration rollback needs a versioned plan and a test against backups. Cancel queued duplicate runs before restoring snapshots and verify pending outbox lineage. Do not resume an old approval or expired scoped credentials after restore.

Retain audit metadata with a documented retention period. Remove no-longer-needed audio and private source artifacts. Keep reproducibility by preserving opaque hashes and approved summaries separately. Never log API keys, branch auth or entire raw conversations to publicly visible CI.

[Architecture](../architecture.md) · [Setup](INTEGRATIONS.md) · [Verification](EXPERIMENT_PROTOCOL.md)
