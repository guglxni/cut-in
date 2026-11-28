# Rollback and restore (CI-27)

Two independent things can be rolled back. Do not treat one as the other.

| What | How | Who | Record |
| --- | --- | --- | --- |
| Report image | `scripts/rollback_image.sh <registry>/cut-in@sha256:<digest>` (dry run), then `--execute` | Approved Azure operator | Before and after image, ready revision, smoke result |
| Model policy pointer | `Staging.rollback(target, to_revision, actor, expected_revision)` | Configured promoter | New pointer revision with kind `rollback`; history is kept |

## Order of work

1. Stop paid run submission. Note the active image digest and pointer revision.
2. Snapshot the evidence store: `ops.backup(store, new_path)`; keep the returned SHA-256.
3. Roll back only the thing that is wrong.
4. For the image, run `ops.smoke(base_url)` from a permitted network and confirm the ready revision.
5. For either, check evidence with `ops.unreachable(manifest, root)`; it must return nothing.
6. Restore a store with `ops.restore(snapshot, new_path, sha256)`, then point the service at the new
   path. A restore never overwrites, so the damaged store stays for diagnosis.

## Boundaries

- The report host runs no generated code. Probes, agents and graders stay in the private Nasiko worker
  sandbox, which this runbook does not manage.
- Provider keys stay in Nasiko and Azure secret stores, never in snapshots or evidence.
- Paid resources and staging updates need authorization first.

## Not yet verified

No Azure command has run. There is no deployed app, image or revision (CI-01 provides the build and
deploy scripts). Only the local pointer, backup, restore and script argument checks are tested.
