# Cut In

**Is a cheaper model good enough for your own work, and which of a cheap model's changes should a stronger model keep?**

Cut In is built on [Nasiko](https://github.com/Nasiko-Labs/nasiko), the open-source agent runtime, for the Talk-N-Ops buildathon. It does three things:

1. **Opens Nasiko's replay evals to Python.** Nasiko could only turn Rust (Cargo) work into eval tasks. Cut In adds pytest repositories, so Claude Code sessions in Python projects become private, SWE-bench-style benchmarks.
2. **Gates a model switch on evidence.** `nasiko eval gate` and a Decision step on Nasiko's Evals page pair two models on the same tasks, using the router's own costs. They block a switch that would make results worse.
3. **Tests patch handoff.** A cheap model drafts a fix. Cut In tests which of its changes help, then measures whether a stronger model does better starting from the full draft, a tested subset, or a clean checkout.

The release-review design routes staging requests through AgntID. The tested fixture binds writes to the active task, recorded gate, model pair and expected revision. A live AgntID decision and Nasiko approval are still outstanding.

> **Status, 28 November 2026.** Python evals, the gate and the AgntID path are built and tested with controlled and synthetic data. **No priced model run has happened yet.** The Nasiko screenshots use its mock service. The patch explorer uses an isolated arithmetic fixture. A measured model result requires a priced run. Real numbers come with [#57](https://github.com/guglxni/cut-in/issues/57).

**Contents:** [See it](#see-it) · [UI components](#ui-components) · [How it works](#how-it-works) · [Command line](#command-line) · [Repository map](#repository-map) · [Build status](#build-status) · [Run it locally](#run-it-locally) · [Work on Cut In](#work-on-cut-in)

---

## See it

### Native Nasiko Evals with Python support

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/evidence/native-ui/after-dark.png">
  <img alt="Nasiko Evals, Dataset step: the task list is headed 'Tasks · Python · Rust'. Each task shows its repository, language and status, for example 'acme/billing · Python · Verified'. One Rust task is greyed out as 'Not usable · gate: NoFailToPass'. The Models box ticks Claude Opus 4 and Claude Sonnet 4, both marked Used." src="docs/evidence/native-ui/after-light.png">
</picture>

The Dataset step after Cut In's changes. Python and Rust tasks sit in one dataset. Each row says which language it is and whether it passed qualification and screening. The stepper now has a fourth step, **Decision**.

| Before (Nasiko `f9ad869`) | After (Cut In integration) |
| --- | --- |
| ![The original Dataset step: three steps, and task rows without a language](docs/evidence/native-ui/before-light.png) | ![The revised Dataset step: four steps, and task rows labelled Python or Rust](docs/evidence/native-ui/after-light.png) |

Dark mode: [before](docs/evidence/native-ui/before-dark.png) · [after](docs/evidence/native-ui/after-dark.png)

### The Decision step

![Decision step: 'Model in use: Claude Opus 4', 'Switch to: Claude Sonnet 4', an orange badge 'Not enough evidence to decide', '0 paired tasks', and the reason 'An attempt has no router price yet.'](docs/evidence/native-ui/decision.png)

The mock run has no settled router prices, so Decision refuses to recommend a switch and says why. A cheaper model without a real price can never be reported as cheaper.

▶ **[17-second walkthrough](docs/evidence/native-ui/walkthrough.mp4):** four synthetic sessions, then the dataset, the comparison and the decision. The [capture notes](docs/evidence/native-ui/README.md) explain how it was recorded.

---

## UI components

Cut In has two interfaces:

- **Nasiko's Evals page**, extended in Nasiko's own code. The server ships it.
- **The patch handoff explorer**, Cut In's own report app in `apps/web`, packaged for Azure Container Apps. The staging deployment is pending.

### A. Nasiko Evals page (`ui/shared/features/src/evals/` on the `nasiko/*` branches)

The page is a four-step stepper. A step opens once what it shows exists. The dataset and the run live in the URL (`?dataset=`, `?run=`), so a person can leave a long build or run and come back.

```
 ●───────────────●───────────────●───────────────●
 Sessions        Dataset         Compare         Decision
 tick work       pick tasks      task × model    can we switch
 to replay       and models      results         to a cheaper model?
```

| Step | Components | What changed for Python |
| --- | --- | --- |
| **1. Sessions** | Session table: title, repository, turns, cost, models and eligibility. A disabled row says why it can't be used (no chat history, no repository, GitHub not connected…). Also a **GitHub banner**, and **Saved evals** with links that reopen runs. | Sessions in Python repositories are now eligible. The "only Cargo (Rust) repositories" refusal is gone. |
| **2. Dataset** | **Tasks** box: a checkbox per task, with its **language tag**, status (`Verified`, `Needs review`, `Not usable`) and reject reason. Reviewable tasks get **Approve / Reject** buttons. **Models** box: one checkbox per LLM config, and the model the sessions used is badged **Used**. **Run evals** button. | The box title lists the dataset's languages (`Tasks · Python · Rust`). Each row reads `repo · language · status`. A task whose fix changes how tests run (`conftest.py`, `pyproject.toml`, lock files) is rejected and names the file. |
| **3. Compare** | **Scoreboard** of each model's overall score, with a progress bar and the best model starred. **Comparison table**: one row per task and a column per model plus *Original* (the session's own work). Each cell shows score / 100, router cost and time. A *builder* model, which helped write or screen the tasks, is marked optimistic. | Python tasks are graded by the pytest parser, which reads results exactly as SWE-bench does. |
| **4. Decision** *(new)* | Two **selects**, *Model in use* and *Switch to*. A **verdict badge**: *Switch keeps results*, *Switch blocked: results would get worse*, or *Not enough evidence to decide*. Below it: **paired tasks**, the **resolved-rate change with its 95% range**, the **saving**, and a **reasons list** in plain language. | Everything here is new. The numbers come from the server (`GET /api/evals/runs/{id}/decision`), which runs the same code as `nasiko eval gate`, so the page and a deploy script always agree. |

**Accessibility.** Verdicts are words, never colour alone. Steps announce themselves (`aria-current="step"`), and a step's content takes focus when it opens. The page works in light and dark themes.

**Data and states.** Responses are checked with zod schemas, and an unknown language or reason still renders. The page polls only while a dataset or run is in progress. Every load has a failure state with **Retry**. The mock service (`ui/shared/mocks/src/evals.ts`) serves the whole flow offline with `pnpm run dev`.

### B. Patch handoff explorer (`apps/web/src/main.tsx`)

A single-page React report. It opens on a controlled arithmetic fixture from a [hosted CI run](https://github.com/guglxni/cut-in/actions/runs/46135199023), and you can open any worker report instead.

```
┌ Cut In ─────────────────────────────────────── Experiment design ┐
│ Patch handoff explorer                                           │
│ Toggle a file to see which tests its changes fixed and broke.    │
│ Hosted arithmetic fixture · Controlled example · Hosted run      │
│ [ Open a worker report … ]                                       │
├ Visible probe results ───────────────────────────────────────────┤
│ Include changes:  [x] sum.py   [ ] label.py                      │
│ measured · Selected by the worker                                │
│ Probe            Result                                          │
│ reproduction     pass                                            │
│ preservation     pass                                            │
│ ▸ Checkpoint and evidence                                        │
├ Independent continuation grades ─────────────────────────────────┤
│ Start            Grade        Router charges                     │
│ Full draft       …            ▸ settled USD (expand for ledger)  │
│ Tested subset    …            …                                  │
│ Clean checkout   …            Unavailable                        │
├ Staging decision ────────────────────────────────────────────────┤
│ <decision> · Revision <n> · Receipt … · Report <digest>          │
└──────────────────────────────────────────────────────────────────┘
```

*(Layout sketch. The values are placeholders, not results.)*

| Component | What it does |
| --- | --- |
| **Header** | The `Cut In` wordmark and a link to the [experiment design](docs/PATCH_HANDOFF.md). |
| **Report source** | Names the open report. For the bundled fixture it is labelled *Controlled example* and links to the CI run that produced it. |
| **Open a worker report** | A file input for a worker's JSON export (at most 1 MiB). Before anything renders, `loadEvidence` checks every record against the versioned replay schema: digests, checkpoint ids, variant counts and the probe-matrix digest. A report that doesn't add up is refused with a message, not half-shown. |
| **Visible probe results** | **Include changes** is a checkbox per change group (per file). Ticking groups looks up that exact subset in the frozen probe matrix. A live region announces its state (`measured`, `untested`…) and whether the worker chose it, followed by a table of each probe's result. **Checkpoint and evidence** expands to the checkpoint, variant, matrix digest and the selection (or why the worker abstained). |
| **Continuation grades** | One row per start: *Full draft*, *Tested subset*, *Clean checkout* (or a paired baseline). Each row has its hidden grade and its **router charges**. A settled charge expands to its ledger row and trace id. A missing one says why, never `0`. |
| **Staging decision** | The gate's decision, the pointer revision, the receipt and the report digest. Or *No staging receipt in this report.* |

With the fixture, select only `sum.py` and both probes pass. Add `label.py` and the preservation probe fails. That is the case for handing over a tested subset instead of the whole draft.

---

## How it works

### The patch handoff experiment

![Flowchart: a qualified Python repair, a cheap draft, visible subset testing, three premium starts, independent grades and settled Router charges.](docs/diagrams/replay-flow.svg)

1. **Qualify.** Take a real fix from history and freeze the pre-fix checkout. The fix's tests must fail before it and pass after it, across repeated runs. Flaky tests are dropped.
2. **Draft.** A cheap model attempts the issue. Its patch is split into change groups, one per file.
3. **Probe.** Visible probes check reproduction (the bug is fixed) and preservation (nothing else broke). Up to eight subsets are tested, each in a fresh checkout. The worker abstains when the probe matrix is incomplete.
4. **Continue.** The same stronger model, with the same prompt, runner and remaining budget, finishes from the **full draft**, the **tested subset** and a **clean checkout**.
5. **Grade.** Hidden tests grade the final patch against the canonical base, offline, in a fresh no-network container. Test edits are stripped, and changes to the test runner's own files make the patch invalid.
6. **Price.** Only the Nasiko Router's settled charges count. An unpriced attempt is reported as missing, never as free.

[Method and research](docs/PATCH_HANDOFF.md) · [Grading protocol](docs/EXPERIMENT_PROTOCOL.md) · [Accounting and uncertainty](docs/EVAL_MATH.md)

### Python in Nasiko's evals

Nasiko turns finished Claude Code sessions into tasks: session → commit → fix and tests → gate → replay on each model → hidden grade. Cut In extends each stage that was Rust-only:

| Stage | Nasiko file | Python behaviour |
| --- | --- | --- |
| Detect | `evals/src/spec.rs` | It accepts a root `pyproject.toml` or `setup.py`, a root `tests/`, and a dependency lock containing pytest 7 or 8 (`uv.lock`, `poetry.lock` or hash-pinned `requirements*.txt`). The image is `python:<x.y>-slim-trixie`, with the version from `.python-version` or `requires-python`. Any other layout is refused with a typed reason. |
| Parse | `evals/src/testlog.rs` | It reads `pytest -rA` summaries exactly like SWE-bench's `parse_log_pytest`, so the public grader can re-check a dataset. |
| Split and scope | `evals/src/harvest.rs`, `server/src/evals/build.rs` | It splits with the repository's own test rules and runs only the test modules the task changes. |
| Protect | `evals/src/spec.rs` (`protected_paths`) | A fix that changes `conftest.py`, pytest or tox config, `pyproject.toml`, lock files or `.pth` files is not a task. A candidate touching a protected runner file receives an invalid patch grade for the whole attempt. |
| Show | `ui/shared/features/src/evals/` | Language tags on tasks and datasets. |

### Release review with AgntID

![Flowchart: Nasiko workers, independent evidence, the Azure report app, and the review flow through Nasiko A2A, AgntID and an isolated staging fixture.](docs/diagrams/system-boundaries.svg)

```
Nasiko agent ─▶ Nasiko MCP gateway ─▶ AgntID runtime ─▶ release-review tools (loopback)
                 approval pause         intent check       digest, revision and actor checks
```

- **Gateway client** (`services/tools/gateway.py`). Nasiko's gateway drops JSON-RPC notifications, prefixes tool names and shares one upstream session per URL. So tasks open and close through AgntID's tool-call fallback, prefixed names are mapped back, and every call carries its own `agntid_task_id`. [Details](docs/AGNTID_NASIKO_GATEWAY.md)
- **Guarded model switch** (`services/tools/release_review.py`). `propose_model_switch` moves the default-model pointer only when three things hold: the run's `nasiko eval gate` verdict is `pass`, the run and candidate match the server's configuration, and the actor and revision check out. A review-only task must be denied by AgntID. A blocked gate is refused by the fixture, even under an authorized task.
- **Scenario** (`services/tools/intent_scenario.py`). The same actor and tools run under review-only and authorized tasks. Each denial is attributed to the layer that made it: `runtime` (AgntID) or `fixture` (Cut In). Intent enforcement is claimed only when the runtime itself told the two tasks apart.

Live AgntID enforcement and Nasiko's approval pause still need a deployment. [AgntID scenario](docs/AGNTID_TRACK.md) · [Integration contract](docs/AGNTID_NASIKO_INTEGRATION.md)

---

## Command line

`nasiko eval gate`: should a team switch to a cheaper model?

```bash
nasiko eval gate <run-id> --candidate claude-sonnet --reference claude-opus \
  --max-quality-loss 0.05 --min-savings 0.2 --min-tasks 10 --json
```

| Exit | Verdict | When |
| --- | --- | --- |
| `0` | pass | The low end of the paired 95% range stays above `-max-quality-loss`, and the saving reaches `min-savings` |
| `1` | block | Results could drop by more than allowed, or the saving is too small |
| `2` | insufficient evidence | The run isn't finished, an attempt is ungraded or unpriced, a task is unpaired, there are too few paired tasks, or a model name is ambiguous |

Only first attempts count, paired by task. The range is a seeded bootstrap, so the same run always gives the same answer. A deploy script can stop on a non-zero exit.

---

## Repository map

| Path | What lives there |
| --- | --- |
| `apps/web/` | The patch handoff explorer (React, TypeScript, Vite). `src/contracts/` holds the replay schema, its generated types and the evidence loader. |
| `services/control/` | FastAPI control service (`cut_in_control`), plus source intake (`admission.py`), the evidence-gated staging policy (`gate.py`), Codex session import (`codex.py`), intake yield comparison (`yields.py`), backup and smoke checks (`ops.py`), and evidence packaging (`package.py`). |
| `services/worker/` | pytest and `node --test` layouts, sandboxed runners, fresh workspaces, hidden grading, qualification, subset selection, the native baseline and agent runners. |
| `services/tools/` | Booking and notification fixtures, the A2A text pair, the AgntID gateway client, release-review tools and the intent scenario. |
| `contracts/` | Example records for the versioned contracts. |
| `docs/` | Design, protocol, integration and evidence docs. Screenshots are in `docs/evidence/native-ui/`. |
| `nasiko/*` branches | Changes to Nasiko itself. `nasiko/base` is Nasiko `f9ad869`, plus review-only CI commits that never go upstream, plus the reviewed Python and gate work. Unit branches open PRs against it. How the work reaches `Nasiko-Labs/nasiko`: [#71](https://github.com/guglxni/cut-in/issues/71). |

---

## Build status

| Area | State | Links |
| --- | --- | --- |
| App shell, health endpoints, Azure CLI deploy | Merged | [CI-01](https://github.com/guglxni/cut-in/pull/36) |
| Versioned schemas (Python and TypeScript) | Merged | [CI-02](https://github.com/guglxni/cut-in/pull/46) |
| Replay lineage, cursors, staging retries | Merged | [CI-03](https://github.com/guglxni/cut-in/pull/51) |
| Fixtures, intake, private grading | Merged. CI runs isolated grading on a controlled case | [#53](https://github.com/guglxni/cut-in/pull/53) · [#52](https://github.com/guglxni/cut-in/pull/52) |
| Python in Nasiko evals: parser, spec, seams, UI language | Merged into `nasiko/base` | [#68](https://github.com/guglxni/cut-in/pull/68) · [#70](https://github.com/guglxni/cut-in/pull/70) · [#72](https://github.com/guglxni/cut-in/pull/72) · [#73](https://github.com/guglxni/cut-in/pull/73) · [#74](https://github.com/guglxni/cut-in/pull/74) · [#78](https://github.com/guglxni/cut-in/pull/78) · [#81](https://github.com/guglxni/cut-in/pull/81) |
| `nasiko eval gate` | Merged into `nasiko/base` | [#75](https://github.com/guglxni/cut-in/pull/75) |
| Decision step | Merged into `nasiko/base` | [#80](https://github.com/guglxni/cut-in/pull/80) · [#85](https://github.com/guglxni/cut-in/pull/85) |
| AgntID gateway path and guarded switch | Merged. Tested with the pinned SDK; no live runtime yet | [#77](https://github.com/guglxni/cut-in/pull/77) · [#79](https://github.com/guglxni/cut-in/pull/79) |
| Nasiko Router preflight and settled usage | Merged and tested offline. A paid workspace is pending | [CI-07](https://github.com/guglxni/cut-in/pull/47) |
| Azure staging CI/CD | Builds in ACR, deploys by digest, checks the ready revision over HTTP | [Workflow](.github/workflows/ci.yml) · [Runbook](docs/AZURE_DEPLOYMENT.md) |
| **Real priced results** | **Pending.** Needs an authorized Nasiko workspace, consented Python sessions and two priced Router models | [#57](https://github.com/guglxni/cut-in/issues/57) · [CI-09](https://github.com/guglxni/cut-in/issues/9) · [CI-25](https://github.com/guglxni/cut-in/issues/25) |
| Upstream PRs to `Nasiko-Labs/nasiko` | Not opened. Maintainer agreement comes first | [#63](https://github.com/guglxni/cut-in/issues/63) · [#71](https://github.com/guglxni/cut-in/issues/71) |

[Open issues](https://github.com/guglxni/cut-in/issues) · [Delivery plan](PLAN.md) · [Unit index](planning/README.md) · [Review evidence](docs/security-review.md)

---

## Run it locally

### Cut In app and services

Use Node from `.nvmrc`, Python from `.python-version`, and uv 0.12.1.

```bash
gh repo clone guglxni/cut-in
cd cut-in
npm ci --no-audit --no-fund
npm run check
npm run build
uv sync --project services/control --python "$(cat .python-version)" --locked
services/control/.venv/bin/python -m pytest -q -c services/control/pyproject.toml
services/control/.venv/bin/python -m unittest discover -s services -t .
```

Serve the built browser app and the API together:

```bash
CUT_IN_WEB_ROOT="$PWD/apps/web/dist" services/control/.venv/bin/python -m uvicorn \
  --app-dir services/control cut_in_control.main:runtime_app --factory --port 8080
```

Open `http://127.0.0.1:8080`. Liveness is at `/healthz` and readiness at `/readyz`. For frontend-only work, run `npm run dev` (port 5173).

### Nasiko Evals with Cut In's changes (mock data, no server)

```bash
git fetch origin 'refs/heads/nasiko/*:refs/remotes/origin/nasiko/*'
git switch --detach origin/nasiko/base
cd ui
pnpm install --frozen-lockfile
pnpm run dev
# http://localhost:3000/evals
```

The native branch includes Python support, `nasiko eval gate` and the Decision step. Use the pnpm version specified in `ui/package.json`. [Native Decision](https://github.com/guglxni/cut-in/pull/80)

GitHub Actions checks every PR. On `main`, the Azure job builds the tested commit in ACR and verifies the exact image digest on the ready Container Apps revision ([runbook](docs/AZURE_DEPLOYMENT.md)).

---

## Work on Cut In

| Task | Read |
| --- | --- |
| Understand the scope | [PRD](prd.md) · [requirements](REQUIREMENTS.md) · [research](docs/RESEARCH.md) |
| Extend Nasiko replay | [Pinned upstreams](docs/INTEGRATIONS.md) · [pytest qualification](docs/CODING_EVALS.md) · [API contract](docs/API_CONTRACT.md) |
| Pick an issue | [Agent instructions](AGENTS.md) · [AI-DLC](docs/AIDLC.md) · [GitHub workflow](docs/GITHUB_WORKFLOW.md) |
| Prepare evidence and the demo | [Operations](docs/OPERATIONS.md) · [submission](docs/SUBMISSION.md) · [three-minute demo](docs/DEMO.md) |

**Rules.** Every model call goes through the Nasiko Router. Keep provider credentials, raw sessions and hidden grading artifacts out of git. Grading runs without network. One case can demonstrate the mechanism but never justifies a general rollout.
