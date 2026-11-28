# API and event contract

This is the proposed version-1 contract. Implement adapters in small Units and record schema changes in the PR. HTTP calls use authenticated application sessions. Inbound provider callbacks authenticate separately. Attempt namespaces, project and actor are resolved on the server.

## Resources

| Route | Behavior |
| --- | --- |
| `POST /v1/sources` | Register an allowed source import and provenance metadata. Returns a job ID |
| `GET /v1/cases/{id}` | Return source-safe case summary, checkpoints, admissibility and schema version |
| `POST /v1/cases/{id}/freeze` | Reviewer freezes the manifest and hidden grader output reference |
| `POST /v1/voice/token` | Mint one authorized voice session for the selected case |
| `POST /v1/webhooks/elevenlabs` | Validate and deduplicate an opted-in hosted agent callback |
| `POST /v1/runs` | Enqueue a matched run for a frozen manifest and specified arms. Idempotency key required |
| `GET /v1/runs/{id}` | Return a sanitized summary, attempt state, priced evidence readiness and next event cursor |
| `GET /v1/runs/{id}/events` | Authenticated SSE. Use event ID as cursor; reset to snapshot if needed |
| `POST /v1/proposals/{id}/approve` | Bind authenticated approval to exact proposal, scope and current intent. Optional Nasiko resume bridge |
| `GET /v1/reports/{id}` | Return immutable evidence manifest and aggregate report |
| `POST /v1/releases/evaluate` | Compute verdict for exact candidate tuple, frozen gate policy and report |
| `POST /v1/staging/promotions` | Authorized compare-and-set against expected active version and qualifying evidence |

HTTP: use 202 for queued work, 409 for revision/duplicate conflict with mismatched fingerprint, 422 for invalid input, 403 for scope denials. Bind idempotency to actor, endpoint, and body fingerprint within a project. Never turn an authorization error into an apparent success.

## Domain records

- `SourceRecord` has ID, kind, locator or private artifact ref, content hash, collection time, sharing class, import decisions and normalized session identity.
- `CaseManifest` has schema version, provenance IDs, source case ID, typed mode, `historical` or `derived` origin, visible input references, snapshot hash, anchor, frozen policy/rubric, version metadata and budgets. Hidden expected state is referenced only in the server/grader view.
- `Attempt` has its own namespace, run and case IDs, arm, repeat index, model config ID, observed model, agent or harness revision, idempotency context, typed lifecycle and evidence IDs.
- `Proposal` carries exact typed args, digest, actor/task/resource refs, base and intent revisions, expiry and idempotency definition. The service resolves trusted IDs and validates them at commit.
- `CostEvidence` carries source, trace IDs or unique usage IDs, observed model/provider, cost USD, usage, settled/estimated mode and collection time.
- `Grade` has immutable checks with expectation class, observed summary, evidence pointer and pass/fail/unavailable state. Redact assertion contents for model-facing or shared views.
- `ReleaseVerdict` binds dataset, policy, report, config and artifact digests, reason codes, approving actor and previous release. Verdicts are qualified, blocked or insufficient evidence.

## Event envelope

```json
{
  "schema_version": 1,
  "event_id": "evt_example",
  "run_id": "run_example",
  "attempt_id": "attempt_example",
  "sequence": 42,
  "type": "action.committed",
  "occurred_at": "2026-11-28T12:00:00Z",
  "source": "fixture-service",
  "correlation": {
    "trace_id": "app_stored_router_trace",
    "conversation_id": "optional_provider_reference",
    "task_id": "optional_policy_reference",
    "action_id": "action_example",
    "intent_revision": 2
  },
  "payload": {
    "resource_revision": 9,
    "proposal_digest": "example_digest"
  }
}
```

Per-run sequence order is authoritative within the replay. Deduplicate on provider/source event ID and enforce a unique per-run sequence. Add clock source and monotonic offset for client playback, without assuming it equals server time.

| Family | Events |
| --- | --- |
| Voice | `voice.interrupted`, `voice.transcript_finalized`, `voice.playback_started`, `voice.playback_stopped` |
| Intent | `intent.updated`, `intent.unchanged`, `intent.superseded` |
| Tool | `action.proposed`, `action.authorized`, `action.denied`, `action.committed`, `action.compensated` |
| Human | `approval.requested`, `approval.resolved`, `approval.expired` |
| Runner | `attempt.queued`, `attempt.restored`, `attempt.finished`, `attempt.failed` |
| Report | `grade.completed`, `cost.settled`, `release.evaluated`, `release.promoted` |

A voice interrupt is not an action record. A tool result is not approval. A denied proposal produces no business mutation. Commit and its ordered event are persisted atomically. A compensation references the earlier committed record.

[Architecture](../architecture.md) · [Requirements](../REQUIREMENTS.md)
