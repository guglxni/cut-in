# Development and operations

Use GitHub CLI, the repo's eventual Node/Python locks, and the versioned Nasiko workspace. When extending native code use the organizer's Rust 1.88+ baseline and the pinned Nasiko toolchain. Keep upstream checkouts as siblings. Run host checks with synthetic data first, then native and true priced smoke against the approved Nasiko server.

## Run checks in order

1. From a clean checkout, verify tool versions, locks, healthy report/API shell and offline checks.
2. Verify Nasiko workspace, batch sandbox, eligible source and two priced configurations. Record native baseline before enabling Python.
3. Validate repeated qualification on a real Python case. Run candidate and no-network grade separately. Check Router settlement and model identity against run IDs.
4. Export the report and exercise the staging pointer compare-and-set. Check that out-of-scope, invalid or incomplete evidence cannot change the pointer.
5. Reproduce the exact evidence on the approved Azure staging target. Set explicit resource, identity and network configuration. [Azure CLI runbook](AZURE_DEPLOYMENT.md)

| Symptom | Inspect |
| --- | --- |
| No eligible tasks | Source rights, test split, supported project layout, linkage and repeated gate log |
| Python gate unstable | Lock, interpreter, isolated collection, selected node IDs, timeouts and state shared across runs |
| Missing charge | Attempt/trace link, observed model, pricing and settlement. Do not price offline from tokens. |
| Surprising failure | Runner/harness status, apply result, independent test IDs, case family and audit evidence |
| Staging blocked | Exact candidate and evidence tuple, policy version, valid pair count and expected pointer revision |

Provider secrets stay in Nasiko or the approved secret store. Keep candidate, grader and published artifacts separate. Expose only approved report routes and authenticated control operations. Version durable state and retention decisions. Re-test backup and recovery with synthetic data first, recording deadlines, exact backup selection and restored pointers.

Rollback of the report/control container restores a known-good image digest. Rollback of a staging model pointer requires an audited compare-and-set. Treat state migrations separately from both operations. [Architecture](../architecture.md)
