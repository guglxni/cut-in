# Control API and evidence contract

CI-02 owns the versioned records and examples. Public examples use synthetic IDs. The persisted private artifacts and redacted public views have separate schemas and permissions.

| Record | Required fields and interpretation |
| --- | --- |
| Source | Immutable source and cluster IDs, kind, rights decision, permissible locator, base/fix or agent version, content digest and disposition. |
| Public task | Schema, task digest, visible prompt and snapshot, language and adapter, runner/image, attempt bounds and public probe suite ID. |
| Private grader manifest | Associated task and canonical base, mandatory assertion IDs, private overlay and stability policy, qualification attestations and restricted reference fix digest. |
| Probe suite | Ordered approved reproduction and preservation probes, digests of definitions, trusted test runner/image, initial qualified outcomes and rules for invalid or unstable results. |
| Draft checkpoint | Source/task, cheap call and attempt IDs, canonical base and image, cleanly reconstructed draft digest, grouping and budget versions, eligible scope, observed model and artifact ACL. |
| Patch variant | Checkpoint, canonically ordered group IDs, normalized applied patch and checkout digest, per-probe status, artifact provenance and sandbox timing. The empty base is represented explicitly. |
| Selection | Probe matrix digest, selected variant digest or typed abstention, frozen rule, score, tie-break and search coverage. Selection cannot read private grader inputs. |
| Attempt | Run/task IDs, arm (baseline, full, selected or clean), checkpoint and starting variant where relevant, scoped budget, effective model, patch relative to canonical base, terminal state, grade, pricing state and trace refs. |
| Cost evidence | Unique Router invocation/ledger pointer, attribution to prefix or continuation, currency, exact amount, status and timestamp. |
| Report | Exact task/runner/policy IDs, manifest of pair or triple eligibility, raw outcomes, costs and probe coverage, actual-bill and policy ledgers and uncertainty. |
| Staging pointer | Target, active policy digest and revision, reference policy, proposal, evidence/rule digests, decision reasoning and receipt. |

An attempt can be queued, running or terminal. Terminal grade is resolved, unresolved, invalid or unavailable. A measured assertion failure differs from a collection failure, timeout and missing result. Cost is pending, settled, unavailable or inconsistent. Zero is valid only if observed as settled. Persist exact decimal values and explicit currency. Immutable reports can be superseded by a new revision with changed evidence.

## Optional release-review receipt

Bind a verified actor and reviewer to a protected operation and canonical tool-argument digest. Join the exact report and policy digests, expected fixture revision, Nasiko A2A and Router identifiers, authenticated human approval and actual AgntID task/decision identifiers when present. Persist task lifecycle, shortlist, policy decision, approval, runtime review and committed effect as distinct facts. The public record carries redacted references and availability. Keep raw runtime metadata, private policy contents and credentials outside model inputs and browser responses. [Verified capability and decision boundaries](AGNTID_NASIKO_INTEGRATION.md)

## Planned endpoints

| Method and path | Behavior |
| --- | --- |
| `GET /healthz`, `GET /readyz` | Liveness and configured service readiness. |
| `GET /api/v1/corpora/{id}` | Frozen source and eligibility funnel, approved public task metadata. |
| `POST /api/v1/runs` | Authorized idempotent paid submission for a configured corpus, runner and plan with explicit limits. |
| `GET /api/v1/runs/{id}/events` | Ordered progress and evidence references with stable retry/read cursor. |
| `GET /api/v1/checkpoints/{id}/variants` | Recorded group IDs, public probe matrix, explicit unsupported and untested states, selected variant digest. |
| `POST /api/v1/checkpoints/{id}/variants/{variant}/verify` | Optional authorized bounded visible-probe re-run in the approved sandbox. A new result gets a new execution ID. |
| `GET /api/v1/reports/{id}` | Evidence revision, paired/three-arm outcomes, costs, coverage, redacted links. |
| `POST /api/v1/releases/{target}/evaluate` | Evaluate exact frozen policy and evidence. Return pass, block or insufficient evidence with typed reasons. |
| `POST /api/v1/releases/{target}/promote` | Authorized compare-and-set of a qualifying policy and expected pointer revision. |

Bind idempotency to actor, project, endpoint and canonical request. Return explicit denied, conflict, unavailable and insufficient-evidence outcomes. Use artifact ACLs and role-specific schemas to avoid exporting hidden IDs or private transcripts. A browser toggle can change a read view without enqueuing paid work or editing an immutable result. [Architecture](../architecture.md) · [Acceptance](EXPERIMENT_PROTOCOL.md)
