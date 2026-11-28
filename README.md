# Cut In

**Which parts of a cheap coding model’s patch should a stronger model keep?**

Cut In extends Nasiko replay to Python and pytest. It starts a real fix with a cheaper model, tests parts of the draft, and compares the same stronger model finishing from three starting points.

| Start | What the comparison tests |
| --- | --- |
| Full draft | Does carrying every change help the next model finish? |
| Tested subset | Does keeping the changes that improve visible behavior make the handoff better? |
| Clean checkout | Would restarting from the original code produce a better result? |

The successor runs share a model, prompt, harness, and remaining budget. Selection uses frozen visible tests. A different, private suite grades the final patches in fresh sandboxes. Actual Nasiko Router charges show what each path costs.

## What the demo shows

Open a real fix and toggle a change group to see the recorded results for that exact patch subset. Then inspect the three successor grades and Router charges. A separate staging decision records whether the proposed handoff policy has enough evidence to replace the active policy. [Research and implementation design](docs/PATCH_HANDOFF.md) · [Demo walkthrough](docs/DEMO.md)

## Build status

The documentation describes the target behavior. The [live Unit index](planning/README.md) and [delivery board](https://github.com/users/guglxni/projects/3/views/1) show which parts have been implemented and verified.

- [CI-01](https://github.com/guglxni/cut-in/issues/1) establishes the locked web/API foundation and Azure CLI deployment path.
- [CI-09](https://github.com/guglxni/cut-in/issues/9) implements deterministic subset selection.
- [CI-25](https://github.com/guglxni/cut-in/issues/25) runs the matched Nasiko handoff pilot.
- [CI-24](https://github.com/guglxni/cut-in/issues/24) tests whether the policy holds up on held-out work.

## Optional AgntID track

The separate Agent Security Challenge track uses a text reviewer to test whether inspecting a handoff report grants permission to stage a policy. It compares review-only and explicitly authorized task contexts against a synthetic staging pointer. [AgntID track and event requirements](docs/AGNTID_TRACK.md)

## Get the source

```bash
gh auth status
gh repo clone guglxni/cut-in
cd cut-in
gh issue list --limit 50
```

| Task | Documentation |
| --- | --- |
| Understand the project | [PRD](prd.md), [architecture](architecture.md), [requirements](REQUIREMENTS.md), [plan](PLAN.md) |
| Extend Nasiko | [Pinned checkouts and setup](docs/INTEGRATIONS.md), [pytest qualification](docs/CODING_EVALS.md), [API contract](docs/API_CONTRACT.md) |
| Reproduce evidence | [Experiment protocol](docs/EXPERIMENT_PROTOCOL.md), [evaluation math](docs/EVAL_MATH.md), [research](docs/RESEARCH.md) |
| Implement or deploy | [Agent instructions](AGENTS.md), [GitHub workflow](docs/GITHUB_WORKFLOW.md), [Azure CLI runbook](docs/AZURE_DEPLOYMENT.md) |

The repo is private. Run authorized model calls through Nasiko Router. Keep raw sessions, credentials and hidden grading artifacts outside git. Build the Cut In deployment image in Azure Container Registry and run it in Azure Container Apps. The report host does not execute generated patches.

## Run the app shell

Use Node from `.nvmrc`, Python from `.python-version`, and uv 0.12.1. Install the locks from the repository root.

```bash
npm ci --no-audit --no-fund
npm run check
npm run build
uv sync --project services/control --python "$(cat .python-version)" --locked
services/control/.venv/bin/python -m pytest -q -c services/control/pyproject.toml
```

Serve the built browser and API together.

```bash
CUT_IN_WEB_ROOT="$PWD/apps/web/dist" services/control/.venv/bin/python -m uvicorn \
  --app-dir services/control cut_in_control.main:runtime_app --factory --port 8080
```

Open `http://127.0.0.1:8080`. The shell introduces the three replay branches. Replays, patch subsets and model billing arrive in later Units. `/healthz` shows process liveness and `/readyz` checks the configured browser build. For frontend-only development, run `npm run dev` on port 5173.

Dependency installation needs package-registry access. Type checking, builds and tests then run without provider or cloud credentials. The [Azure CLI runbook](docs/AZURE_DEPLOYMENT.md) covers the remote ACR build and deployment.
