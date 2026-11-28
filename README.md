# Cut In

Cut In extends Nasiko's private evaluation workflow to Python and turns the results into a release decision. Start a real Python fix with a cheap model, test which parts of its patch are worth keeping, and measure how a stronger model finishes from that subset. Nasiko records the hidden grade and settled Router cost for each continuation. [Patch handoff design](docs/PATCH_HANDOFF.md)

The planned Talk-N-Ops submission is a real pytest replay, an interactive patch-subset experiment, and a functional staging gate. Start with the [PRD](prd.md) and [delivery plan](PLAN.md). The [issue board](https://github.com/users/guglxni/projects/3/views/1) tracks implementation.

```bash
gh auth status
gh repo clone guglxni/cut-in
cd cut-in
gh issue list --limit 50
```

| Need | Read |
| --- | --- |
| Pick a Unit | [Agent rules](AGENTS.md), [Unit index](planning/README.md), [AI-DLC](docs/AIDLC.md), [GitHub workflow](docs/GITHUB_WORKFLOW.md) |
| Build the replay pipeline | [Architecture](architecture.md), [Nasiko checkouts and setup](docs/INTEGRATIONS.md), [Python evaluation](docs/CODING_EVALS.md), [Handoff design](docs/PATCH_HANDOFF.md), [API contract](docs/API_CONTRACT.md) |
| Trust the comparison | [Requirements](REQUIREMENTS.md), [experiment protocol](docs/EXPERIMENT_PROTOCOL.md), [evaluation math](docs/EVAL_MATH.md), [research](docs/RESEARCH.md) |
| Prepare to ship | [Design](DESIGN.md), [Azure CLI deployment](docs/AZURE_DEPLOYMENT.md), [operations](docs/OPERATIONS.md), [demo](docs/DEMO.md), [submission](docs/SUBMISSION.md) |

This repo is private. Follow the linked Unit before running commands that require pending code. Keep credentials, private sessions and hidden tests outside git. Use an approved Nasiko workspace for real runs and Azure CLI for Cut In container deployment.
