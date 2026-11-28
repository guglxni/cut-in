# Cut In

**Which changes from a cheap model’s draft should a stronger model keep?**

Cut In is a software-only evaluation project built around [Nasiko](https://github.com/Nasiko-Labs/nasiko). Its Python and pytest worker qualifies repair tasks. The planned paid experiment compares how the same stronger model finishes a real repair from a full cheap draft, a tested subset, or clean code.

## The experiment

![Flowchart showing a qualified Python repair, a cheap draft, visible subset testing, three premium starts, independent grades and settled Router charges.](docs/diagrams/replay-flow.svg)

A replay starts with real fix history and a frozen pre-fix checkout. Visible probes test whether a patch variant restores the reported behavior while preserving existing behavior. The worker groups a draft by changed file and tests up to eight subsets in fresh checkouts. It abstains when the probe matrix is incomplete.

Each premium continuation uses the same model, prompt, runner and remaining budget. A separate, offline test suite grades the final patch from the canonical base. Nasiko Router supplies attributable model charges. The report shows the outcome, cost and evidence coverage for each start. A single case demonstrates the mechanism. A frozen, held-out cohort supports a broader staging recommendation.

[Method and research](docs/PATCH_HANDOFF.md) · [Grading protocol](docs/EXPERIMENT_PROTOCOL.md) · [Accounting and uncertainty](docs/EVAL_MATH.md)

## Execution and release review

![Flowchart showing Nasiko workers, independent evidence, the Azure report app, and the separate review flow through Nasiko A2A, AgntID and an isolated staging fixture.](docs/diagrams/system-boundaries.svg)

The coding experiment runs in approved Nasiko worker sandboxes. Cut In’s app serves control and report surfaces and is packaged for Azure Container Apps. The guarded model-switch path uses an AgntID text reviewer to compare review-only and explicitly authorized task contexts against an isolated staging pointer. The planned combined path joins the Nasiko trace, AgntID decision and independently observed change. The current AgntID evidence includes SDK tests and a live capability inventory. The gateway fixture binds each call to its active task, connector and prepared intent. Staging binds a passing native verdict to the policy, run and model pair. Live enforcement and Nasiko’s human-approval pause still need a deployment. [Gateway review](https://github.com/guglxni/cut-in/pull/77) · [Promotion review](https://github.com/guglxni/cut-in/pull/79)

[Architecture](architecture.md) · [AgntID scenario](docs/AGNTID_TRACK.md) · [Nasiko and AgntID integration](docs/AGNTID_NASIKO_INTEGRATION.md) · [Three-minute demo](docs/DEMO.md)

## Build status

| Work | Status |
| --- | --- |
| React/TypeScript shell, FastAPI health endpoints and Azure CLI deployment path | Merged. [CI-01](https://github.com/guglxni/cut-in/pull/36) |
| Versioned public schemas and matching Python and TypeScript records | Merged. [CI-02](https://github.com/guglxni/cut-in/pull/46) |
| Replay lineage, cursors and staging retries | Merged. [CI-03](https://github.com/guglxni/cut-in/pull/51) |
| Booking and notification fixtures, replay intake and private grading | Merged. Hosted CI exercises isolated grading with a controlled arithmetic case. [Fixtures](https://github.com/guglxni/cut-in/pull/53) · [Worker verification](https://github.com/guglxni/cut-in/pull/52) |
| Release gate, read-only review and evidence packaging | Controlled reports exercise stage, hold, retry, rollback and refusals. [Code review and acceptance evidence](docs/security-review.md) |
| Native Nasiko Evals | The project’s native integration branch adds Python task discovery, mixed-language datasets and a paired model-switch gate. The recorded four-step UI tour ends with the reason pricing evidence is insufficient. [Screenshots and 17-second walkthrough](docs/evidence/native-ui/README.md) · [Native source](https://github.com/guglxni/cut-in/tree/nasiko/base) |
| Nasiko config and settled-usage verifier | Merged and tested offline. The paid workspace preflight is pending. [CI-07](https://github.com/guglxni/cut-in/pull/47) |
| Azure staging CI/CD | GitHub Actions builds remotely in ACR, deploys by digest, and checks the ready revision’s HTTP entry and JavaScript asset from a runner with ingress access. [Workflow](.github/workflows/ci.yml) · [Runbook](docs/AZURE_DEPLOYMENT.md) |
| Patch-subset testing and three priced continuations | The worker has a controlled matrix. A real model checkpoint and measured premium continuations remain pending. [CI-09](https://github.com/guglxni/cut-in/issues/9) · [CI-25](https://github.com/guglxni/cut-in/issues/25) |

[Open issues](https://github.com/guglxni/cut-in/issues) · [Delivery plan](PLAN.md) · [Unit index](planning/README.md)

## Run the patch explorer

The opening view loads the hosted arithmetic fixture. Select just `sum.py` to see both probes pass. Add `label.py` to see the preservation test fail. File selection reads the frozen matrix. Open a worker JSON export to inspect another checkpoint in the browser. The continuation table shows individually recorded grades and Router charges when they accompany that checkpoint. [Hosted fixture](https://github.com/guglxni/cut-in/actions/runs/46135199023)

Use Node from `.nvmrc`, Python from `.python-version`, and uv 0.12.1.

```bash
gh repo clone guglxni/cut-in
cd cut-in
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

Open `http://127.0.0.1:8080`. Check process liveness at `/healthz` and build readiness at `/readyz`. For frontend-only development, use `npm run dev` on port 5173.

GitHub Actions checks every PR. Its Azure staging job builds the tested main commit remotely in ACR and verifies the exact image digest on the ready Container Apps revision. The [Azure CLI runbook](docs/AZURE_DEPLOYMENT.md) covers OIDC setup, manual releases and enabling continuous deployment.

## Work on Cut In

| Task | Documentation |
| --- | --- |
| Understand scope | [PRD](prd.md), [requirements](REQUIREMENTS.md), [research](docs/RESEARCH.md) |
| Extend Nasiko replay | [Pinned upstreams](docs/INTEGRATIONS.md), [pytest qualification](docs/CODING_EVALS.md), [API contract](docs/API_CONTRACT.md) |
| Pick an issue | [Agent instructions](AGENTS.md), [AI-DLC](docs/AIDLC.md), [GitHub workflow](docs/GITHUB_WORKFLOW.md) |
| Prepare evidence | [Operations](docs/OPERATIONS.md), [submission](docs/SUBMISSION.md) |

Keep provider credentials, raw sessions and hidden grading artifacts outside git. Use approved Nasiko workspaces and route model calls through Nasiko Router.
