# Development and operations

Use GitHub CLI, pinned Node/Python tools and an approved Nasiko workspace. Use the pinned Nasiko toolchain and organizer's Rust baseline for native contributions. Keep upstream checkouts as siblings. Run local credential-free checks first and authorize deployment and paid model runs separately.

## Verify in order

1. From a clean checkout, verify tool versions, locks, health endpoints and offline checks.
2. Verify Nasiko's native baseline, approved batch sandbox, real source and two priced configurations. Repeat the pytest gate under the selected environment.
3. Verify the saved cheap patch can be reconstructed, that variant selection uses only frozen visible tests, and that no candidate code executes on the report host.
4. Check the same premium config and effective remaining budget for full, selected and clean starts. Reconcile all settled charges and independent final grades.
5. Serve the redacted matrix and report. Test a release hold, stale revision and an approved change on staging. Record the precise policy/evidence digest. [Contracts](API_CONTRACT.md) · [Azure](AZURE_DEPLOYMENT.md)

| Symptom | Inspect |
| --- | --- |
| Low intake or no valid checkpoint | Rights, layout, test split, probe definitions, draft capture and patch path restrictions. |
| Variant cannot apply or test | Base hash, grouping, indirect dependencies, probe execution and time limits. Preserve invalid state. |
| Visible pass with hidden failure | Internal grader receipt and overlay version. Keep it outside candidate and public logs. |
| Premium arms diverge unexpectedly | Start digests, effective model/prompt, remaining cap, cache and order. Treat one-case variation as scoped evidence. |
| Missing or duplicate cost | Ledger IDs, attempt/trace links, prefix allocation and settlement. Never estimate from token counts. |
| Staging held | Report and policy manifest, price and grade completeness, coverage, critical failures and active pointer revision. |

Bound logs and protect raw session, patch and hidden artifacts. Store only authorized evidence references on the report host. Record retention, backups and restore checks for evidence state before production use. Restore the report image by known digest, and move the model policy pointer with a separate authorized compare-and-set. Revalidate manifest and private artifact reachability after either rollback. [Handoff design](PATCH_HANDOFF.md) · [Architecture](../architecture.md)
