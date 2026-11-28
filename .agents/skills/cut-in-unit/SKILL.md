---
name: cut-in-unit
description: Implement one Cut In Nasiko replay evaluation Unit from its AI-DLC acceptance to a draft PR.
---

# Work a Cut In Unit

Read [AGENTS.md](../../../AGENTS.md), [AI-DLC](../../../docs/AIDLC.md) and the [live Unit index](../../../planning/README.md). Use the stable Unit ID and verify GitHub's native blockers.

1. Read the exact issue and requirement evidence. Select an isolated branch or worktree and record scope, restrictions and positive and negative tests.
2. Keep candidate and grader data boundaries intact. Use the pinned native Nasiko extension points and preserve current callers. Resolve any network, attribution or publication ambiguity before claiming success.
3. Verify the specific failure paths and the observed Router/model or native-run evidence when required. Report unavailable evidence explicitly. For report Units, publish eligibility and denominators. For Azure deployment, record commit, image, revision and smoke.
4. Push the branch and open a draft with `gh pr create --draft --body-file <path>` and `Closes #<number>`. Request human review after verified checks.

[Architecture](../../../architecture.md) · [Python replay](../../../docs/CODING_EVALS.md) · [Experiment protocol](../../../docs/EXPERIMENT_PROTOCOL.md)
