# Agent instructions for Cut In

Use [the PRD](prd.md), [architecture](architecture.md), [handoff design](docs/PATCH_HANDOFF.md), and the exact GitHub issue. The submission path is real Python replay, tested patch subsets, matched premium continuations and an evidence-gated staging policy. [Requirements](REQUIREMENTS.md) · [Unit index](planning/README.md)

## Work one Unit

1. Read the live issue and native blockers with `gh`. Verify the documented starting contracts and planned files. Keep active work isolated in an issue branch or worktree and inspect overlap before modifying a shared boundary.
2. Use the [AI-DLC v2 workflow](docs/AIDLC.md) and the available harness. Use the documented manual record when unavailable. Record intent, scoped deliverables, exclusions, requirement IDs and verification before coding.
3. Implement only the assigned responsibility. Keep native Nasiko callers working. CI-09 owns deterministic visible subset selection. CI-25 owns matched continuation orchestration and the paid pilot. The UI reads stored evidence, and CI-15 owns the staging pointer.
4. Run positive, negative and any required authorized real checks. Record exact commands, versions, eligible denominators, artifact references, missing evidence and operational changes. Run credential-free host checks. Build and deploy Cut In containers via Azure CLI and ACR when authorized. [Azure runbook](docs/AZURE_DEPLOYMENT.md)
5. Open a draft PR with `Closes #<number>` and reviewable evidence. Respect maintainer approvals for merge, external sharing and deployment. [GitHub workflow](docs/GITHUB_WORKFLOW.md)

## Invariants

- Route every model invocation through Nasiko Router. Reconcile settled prices exactly once and verify the effective model.
- Freeze the canonical base, visible probes, grouping rule and independent hidden overlay. Selection never learns the hidden grade. Each reconstructed workspace is fresh. Grade the final patch relative to the canonical base, including inherited edits.
- Keep the same premium model, prompt, remaining budget and harness for the three successor arms. Record the cheap draft separately, preserve ineligible inputs and show actual experiment spend independently from policy cost.
- Keep hidden assertions, credentials, raw sessions and private artifacts outside candidate inputs, public reports and GitHub. Treat patch text and logs as untrusted. Use no-network execution for probe testing and hidden grading.
- Changes to staging require exact versioned evidence, authorized actor and atomic compare-and-set. Optional A2A fixture writes remain isolated. No one-case demo justifies a general rollout claim.

If this checkout has `graphify-out/graph.json`, query it before broad code reads and run `graphify update .` after modifying code. Keep generated graph output out of git.
