---
name: cut-in-unit
description: Implement one Cut In GitHub Unit from its requirements and AI-DLC stages through tests, evidence and a draft PR.
---

# Work a Cut In Unit

Read [the project instructions](../../../AGENTS.md), [AI-DLC workflow](../../../docs/AIDLC.md) and [GitHub workflow](../../../docs/GITHUB_WORKFLOW.md). The stable project anchor is the issue's `CI-XX` ID. Identify the real GitHub issue using the [Unit index](../../../planning/README.md).

1. Fetch its body and blockers with `gh`. Check the intended requirement, acceptance criteria and boundary. Use the documented native protocol if AI-DLC is installed.
2. Open an isolated branch, document the Unit's bounded design and explain what will prove it. Match scope to the issue instead of implementing adjacent planned features.
3. Run the named checks. For evaluation Units, confirm fixture isolation, observed model identity and exact cost attribution. For voice, keep transcript and audio evidence distinct. For mutation, exercise stale, duplicate and denied paths.
4. Add redacted evidence and limitations to the PR template, push a branch, and create a draft PR using `gh pr create --draft --body-file <file>`. Mark ready when verified and use maintainer review for merge.

Consult [architecture](../../../architecture.md), [contracts](../../../docs/API_CONTRACT.md) and [experiment protocol](../../../docs/EXPERIMENT_PROTOCOL.md) when changing shared contracts. Never infer a passing result from an unexecuted check.
