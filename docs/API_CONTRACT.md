# Control API and evidence contract

This document proposes the first version for CI-02. Public examples use synthetic records.

| Record | Required fields and interpretation |
| --- | --- |
| Source | `source_id`, `kind` (session, public_commit, deployed_text, synthetic), rights status, repository/source reference, base/fix or agent version, source digest and disposition |
| Candidate task | `task_id`, `schema_version`, `task_digest`, eligible provenance reference, visible prompt, public snapshot ID, language/adapter, frozen image, runner and bounds |
| Grader manifest | Separate access-controlled task digest, fix reference, hidden overlay digest, assertion IDs, stability and execution policy |
| Run | `run_id`, corpus revision, reference/candidate config IDs, runner, attempt budget, policy revision, eligibility mode and initialization status |
| Attempt | `attempt_id`, run/task IDs, config and observed model IDs, retry index, status, grade and settled cost status, trace refs |
| Event | Entity/run IDs, stream sequence, event type, producer, timestamp, optional causation ID and public/private payload version |
| Cost evidence | Router row/trace reference, linked attempt, currency, exact decimal amount, status and settlement timestamp |
| Report | Model/config IDs, corpus/runner digests, raw denominators, paired table, slice and failure views, pricing evidence, uncertainty, completeness and manifest revision |
| Staging release | Target name, pointer revision, active config digest, proposed config digest, report/policy digests, decision status and reason IDs |

Keep execution and outcome independent. An attempt progresses through queued, running and terminal stages. At terminal, grade is resolved, unresolved, invalid or unavailable. A stable assertion failure is unresolved. A runner crash or incomplete grade stays invalid or unavailable as appropriate. Cost is pending, settled, unavailable or inconsistent. An observed zero price is a settled value. Use exact decimal strings in wire data and require a known currency. Prohibit grade or charge backfills without auditable revisions.

## Endpoints for implementation

| Method and path | Behavior |
| --- | --- |
| `GET /healthz`, `GET /readyz` | Process liveness and configured runtime readiness |
| `GET /api/v1/corpora/{id}` | Frozen source funnel and public task metadata |
| `POST /api/v1/runs` | Authorized idempotent submission of an exact corpus, runner and model pair |
| `GET /api/v1/runs/{id}` | Run progress and terminal status |
| `GET /api/v1/runs/{id}/events` | Ordered, filtered paged read or SSE reconnect by cursor |
| `GET /api/v1/reports/{id}` | Frozen summary and redacted task evidence links |
| `POST /api/v1/releases/{target}/evaluate` | Evaluate policy over an exact report, returning typed reasons |
| `POST /api/v1/releases/{target}/promote` | Authorized compare-and-set for a passing decision and expected pointer revision |

Report and run visibility follow project identity with explicit redaction. No route serializes hidden manifests or raw prompt archives. Do not send Router keys or browser-accessible audit pointers to private resources the viewer cannot read. Return typed conflict for changed expected pointer, insufficient evidence for absent evidence, and explicit model or report mismatch. Idempotent retries preserve prior audit lineage.

[Architecture](../architecture.md) · [Requirements](../REQUIREMENTS.md)
