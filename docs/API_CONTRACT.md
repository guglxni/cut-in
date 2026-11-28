# Control API and evidence contract

CI-02 owns the versioned records and examples. Public examples use synthetic IDs. The persisted private artifacts and redacted public views have separate schemas and permissions.

## Version 1 implementation

Edit the [Python wire records](../services/control/cut_in_control/replay_contracts.py) first. The exporter includes only the public registry and emits the TypeScript workspace's JSON Schema. The asynchronous TypeScript decoder checks this schema and verifies canonical variant digests at runtime. The private grader manifest remains Python-only.

Use the [synthetic exchange fixture](../contracts/examples/replay-v1.json) to develop against the contracts. Compute variant identity from the version, checkpoint, base digest, ordered group IDs and normalized patch digest. Do not include mutable observations such as probe outcomes or elapsed time in that identity. Empty groups use the SHA-256 of empty patch bytes. Reject duplicate or out-of-order group IDs, duplicate probe IDs, incorrect variant digests and impossible coverage counts. Continuations require both checkpoint and start identity. Baselines use independent inputs. Report and staging references describe evidence and decisions; their use still requires application authorization and reconciliation.

Canonical JSON uses compact UTF-8, sorted ASCII keys, unchanged valid Unicode values and JavaScript-safe integers. Monetary amounts are exact nonnegative decimal strings. A settled price requires invocation, trace and ledger references. Pending, unavailable and inconsistent entries carry an explanation code and cannot carry an amount. Structural validation does not authenticate any receipt.

Regenerate both public artifacts from the repository root after changing the Python records.

```bash
PYTHONPATH=services/control services/control/.venv/bin/python scripts/export_replay_schema.py
npm run contracts:generate --workspace @cut-in/web
npm run contracts:test --workspace @cut-in/web
```

GitHub CI verifies both generated artifacts and exercises the same public fixtures in Python and TypeScript. Later Units own persistence, private grading execution, API endpoints, Router observation and policy decisions.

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

### Persist replay lineage

`cut_in_control.replay_store.ReplayStore` stores v1 records in SQLite. Select a private database per authorized project. Bind the caller's authenticated actor, idempotency key and canonical input digest when calling `submit`. Repeating the request returns its original run ID. A changed digest on the same key raises `Conflict`.

Append the baseline attempt, draft checkpoint, patch variant, continuation and report in dependency order. The store checks every in-run lineage link and freezes attempt inputs. An attempt can advance from queued to running or terminal. Each state remains addressable by its original cursor. Replaying a historical write returns its original cursor. `events(run_id, after, limit)` reads in commit order and returns only cursor, kind, reference and digest. Cursor values can have gaps across runs. `read` returns the latest typed record to the authorized control caller. Keep the database and its SQLite journals on the same durable volume.

The release gate owns the staging pointer in this same project database. Pass a stable `request_id` to `Staging.promote` or `Staging.rollback` for retry recovery. The authorized actor, operation, expected revision, inputs and success receipt are bound in one transaction. A retry after a lost response returns the original receipt, including after a later promotion or rollback. A competing revision or a changed request is refused. Existing callers that omit the key retain their previous compare-and-set behavior.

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

## Public terminal diagnostics

The qualification CLI, public grading receipt, visible matrix and runner comparison expose stage-specific diagnostics. A diagnostic carries a schema version, stage, state, primary code, sorted secondary codes and deduplicated SHA-256 evidence references. Only known reason codes and digests cross that projection. Persist its source receipt with the run. A digest identifies bytes and does not grant access.

The precedence is invalid evidence, instability, an execution or search limit, unsupported layout, measured test failure, ineligibility, then unavailable evidence. Codes at the same level sort lexically. An unknown status becomes `unrecognized_state`. A complete result requires affirmative completion from its producer. The original terminal state stays on the underlying record. This lets a reviewer see both the observed failure and any missing price, and keeps a visible failed probe separate from an independent hidden grade.

For example, the public node-semver task has three layout reasons. Its primary code is `no_tests_directory`, with `unlocked_dependencies` and `unsupported_test_runner` retained. The hosted Python formatting task has a qualified case and its clean base has an independently measured failure. Router-priced model replay diagnostics require the live runs tracked by #8. [Hosted evidence](https://github.com/guglxni/cut-in/actions/runs/46134876789)
