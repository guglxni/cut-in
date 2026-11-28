# Cut In

Cut In turns real agent work into replay tests. Speak a correction, move it across a tool's commit boundary, and inspect the fresh branches. The application shows the conversation, authorization decisions, mutations, and measured Nasiko Router cost that support a model or agent release decision.

This repository currently contains product and engineering plans. Implementation progresses through the linked GitHub Units. Setup and verification commands marked as planned become runnable in the corresponding Unit.

## Start here

| Need | Read |
| --- | --- |
| Product scope and judging criteria | [PRD](prd.md), [requirements](REQUIREMENTS.md), [proposal](PROPOSAL.md) |
| System design and run data | [Architecture](architecture.md), [API and events](docs/API_CONTRACT.md), [design](DESIGN.md) |
| Dependency checkout and integration | [Upstream repos and setup](docs/INTEGRATIONS.md), [coding evals](docs/CODING_EVALS.md), [operations](docs/OPERATIONS.md) |
| Research and rigorous measurement | [Research](docs/RESEARCH.md), [evaluation math](docs/EVAL_MATH.md), [experiment protocol](docs/EXPERIMENT_PROTOCOL.md) |
| Pick up work or open a PR | [Plan](PLAN.md), [AGENTS.md](AGENTS.md), [AI-DLC](docs/AIDLC.md), [GitHub workflow](docs/GITHUB_WORKFLOW.md) |
| Prepare the demo or submission | [Demo](docs/DEMO.md), [submission](docs/SUBMISSION.md) |

## GitHub

- [Repository](https://github.com/guglxni/cut-in)
- [Issues](https://github.com/guglxni/cut-in/issues)
- [Repository-linked delivery board](https://github.com/users/guglxni/projects/3/views/1)
- [Issue index and dependency map](planning/README.md)

Clone with GitHub CLI:

```bash
gh auth status
gh repo clone guglxni/cut-in
cd cut-in
gh issue list --limit 50
```

The repo is private. Use consented or public artifacts for anything that may later be shared. Keep raw sessions, secrets, hidden graders and provider credentials outside git. This is a self-hosted/replay-first plan. The demo and eval targets are isolated fixtures, never real production tools.
