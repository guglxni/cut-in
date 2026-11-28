<div align="center">

<h1>Cut In</h1>

<h3>Is a cheaper model good enough for your work? Prove it on your own code before you switch.</h3>

<p>
Cut In extends <a href="https://github.com/Nasiko-Labs/nasiko">Nasiko</a>'s replay evals from Rust to <b>Python</b>.<br>
It replays a team's own pytest repairs on two models and reports the paired change in resolved rate with a 95% range.<br>
It counts only the Nasiko Router's settled cost, and <b>blocks a model switch</b> that would make results worse.<br>
The promotion tool checks the gate and task authorization. It has been tested with the <b>AgntID SDK</b>.
</p>

<p>
  <a href="https://drive.google.com/drive/folders/1G-c3ulF68l9PVMNTALRO_Gddl4csfWfz"><img alt="Open the demo folder" src="https://img.shields.io/badge/Open_the_demo_folder-EA4335?style=for-the-badge&logo=googledrive&logoColor=white"></a>
  <a href="#see-it"><img alt="See the screens" src="https://img.shields.io/badge/See_the_screens-0b7285?style=for-the-badge"></a>
  <a href="#problem-fit"><img alt="Problem fit" src="https://img.shields.io/badge/Problem_fit-5f3dc4?style=for-the-badge"></a>
  <a href="#run-it-locally"><img alt="Run it" src="https://img.shields.io/badge/Run_it-c2255c?style=for-the-badge"></a>
</p>

<a href="https://drive.google.com/drive/folders/1G-c3ulF68l9PVMNTALRO_Gddl4csfWfz">
  <img alt="Animated walkthrough of Nasiko Evals with Cut In: four sessions are ticked, a mixed Python and Rust dataset is built, two models are compared, and the Decision step says there is not enough evidence because no attempt has a router price." src="docs/evidence/native-ui/walkthrough.gif" width="860">
</a>
<p><sub>Plays in place: Sessions → Dataset → Compare → Decision, on Nasiko's mock data. Click the clip or the red button to open the team’s demo folder on Google Drive. <a href="docs/evidence/native-ui/walkthrough.mp4">MP4 of this clip</a>.</sub></p>

<h4>Built with</h4>

<p>
  <a href="#tech-stack"><img alt="Python, Rust, TypeScript, React, FastAPI, Vite, Tailwind CSS, Node.js, Docker, Azure, GitHub Actions" src="https://skillicons.dev/icons?i=py,rust,ts,react,fastapi,vite,tailwind,nodejs,docker,azure,githubactions&theme=dark"></a>
</p>

<p>
  <img alt="pytest" src="https://img.shields.io/badge/pytest-0A9EDC?style=flat&logo=pytest&logoColor=white">
  <img alt="uv" src="https://img.shields.io/badge/uv-DE5FE9?style=flat&logo=uv&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/Pydantic-E92063?style=flat&logo=pydantic&logoColor=white">
  <img alt="SQLite" src="https://img.shields.io/badge/SQLite-003B57?style=flat&logo=sqlite&logoColor=white">
  <img alt="Vitest" src="https://img.shields.io/badge/Vitest-6E9F18?style=flat&logo=vitest&logoColor=white">
  <img alt="zod" src="https://img.shields.io/badge/zod-3E67B1?style=flat&logo=zod&logoColor=white">
  <img alt="TanStack Query" src="https://img.shields.io/badge/TanStack_Query-FF4154?style=flat&logo=reactquery&logoColor=white">
  <img alt="shadcn/ui" src="https://img.shields.io/badge/shadcn%2Fui-000000?style=flat&logo=shadcnui&logoColor=white">
  <img alt="MCP" src="https://img.shields.io/badge/MCP-000000?style=flat&logo=modelcontextprotocol&logoColor=white">
</p>

<p>
  <a href="https://github.com/Nasiko-Labs/nasiko"><img alt="Built on Nasiko" src="https://img.shields.io/badge/Built_on_Nasiko-111827?style=flat"></a>
  <a href="docs/AGNTID_NASIKO_GATEWAY.md"><img alt="AgntID SDK" src="https://img.shields.io/badge/AgntID_SDK-6d28d9?style=flat"></a>
  <a href="docs/SUBMISSION.md"><img alt="Talk-N-Ops AI Buildathon" src="https://img.shields.io/badge/Talk--N--Ops_AI_Buildathon-ea580c?style=flat"></a>
</p>

</div>

<a name="problem-fit"></a>

## The problem, and how Cut In solves it

> [!NOTE]
> **From the brief:** teams spend most of their AI budget on the biggest model, because nobody can prove a cheaper one would do. Public leaderboards measure someone else's tasks. Nasiko's replay evals already turn a team's own finished Claude Code work into a private, SWE-bench-style benchmark, *"but only in a narrow slice: Claude Code sessions, Rust (Cargo) repositories, and one replay agent. Most teams write Python or TypeScript."* The challenge is to extend Nasiko's evals so more teams can answer *"which model is good enough for our work, and what does it cost?"* with real numbers.

**The answer a team gets.** This is a template; the real numbers come from [#57](https://github.com/guglxni/cut-in/issues/57):

```text
On <your repo> (Python, <T> verified tasks from <S> sessions):
  <cheaper model> resolves <x>% (95% range <lo>–<hi>%) vs <current model> <y>%, at <s>% lower cost per task.
  nasiko eval gate → PASS | BLOCK | NOT ENOUGH EVIDENCE, and the reason.
```

| The brief asks for | What Cut In does | Where |
| --- | --- | --- |
| **Direction 1: more languages.** *"Detect build and test commands for Python (pytest)… and separate test files from the fix, so repositories in those languages can become datasets."* | Detects one well-defined Python shape (`pyproject.toml` or `setup.py`, `tests/`, and a supported lock with pytest 7 or 8) and picks the interpreter. Splits tests from the fix with the repository's own rules, scopes each run to the task's test modules, and preserves pytest node IDs and checks supported outcomes against SWE-bench. | `evals/src/spec.rs`, `testlog.rs`, `harvest.rs`, `server/src/evals/build.rs` · [#54](https://github.com/guglxni/cut-in/issues/54) [#55](https://github.com/guglxni/cut-in/issues/55) [#56](https://github.com/guglxni/cut-in/issues/56) |
| **Direction 3: reports you can act on.** *"Confidence that holds up with few tasks… a recommended model."* | A **Decision** step on the Evals page and `nasiko eval gate`. Both pair two models on the same tasks, give the resolved-rate change with a conservative paired 95% interval, and state the saving. When the data can't support a conclusion, they say *not enough evidence* and why. | `evals/src/switch.rs`, `ui/shared/features/src/evals/` · [#59](https://github.com/guglxni/cut-in/issues/59) [#60](https://github.com/guglxni/cut-in/issues/60) |
| **Bonus:** *"an eval that blocks a deploy or a model switch that would make results worse."* | `nasiko eval gate` exits **1** on a worse switch, so a deploy script stops. The SDK-tested promotion tool requires a passing gate for that exact run and an AgntID-authorized task. Live Nasiko registration and approval receipts are tracked in #61 and #62. | `cli/src/commands/eval/remote.rs`, `services/tools/release_review.py` · [#62](https://github.com/guglxni/cut-in/issues/62) |
| **Trustworthy results (25%):** *"grading that can't be gamed, flaky tests handled, honest error bars, no leaked answers."* | Hidden tests run in a fresh **no-network** container. The grader strips edits to tests. An edit to a protected runner file such as `conftest.py`, `pyproject.toml`, a lock file or a `.pth` file invalidates the entire candidate patch. Repeated gate runs drop flaky tests. An unpriced attempt counts as *insufficient evidence*, never as free. | `spec.rs` `protected_paths`, `gate.rs`, `services/worker/` |
| **Real numbers (20%):** *"run end to end on real data; the conclusion follows from the numbers."* | Every cost is the Nasiko Router's settled figure. The run on real Python sessions is the next step. | [#57](https://github.com/guglxni/cut-in/issues/57) |
| **Engineering quality (20%):** *tests, clean code, `cargo fmt`, `cargo check`, `cargo clippy` with zero warnings.* | Native CI checks formatting, runs Clippy with warnings denied for the reviewed crates, and exercises the evals and UI changes. The combined upstream PR links the implementation and verification. | [Nasiko PR #388](https://github.com/Nasiko-Labs/nasiko/pull/388) · [Scope discussion #386](https://github.com/Nasiko-Labs/nasiko/issues/386) |
| **Demo and clarity (10%):** *a judge understands the result in three minutes.* | One screen gives the verdict, its range, the saving and the reasons. [Walkthrough](docs/evidence/native-ui/walkthrough.mp4) | [Demo plan](docs/DEMO.md) |

*Beyond the brief:* Cut In also asks which of a cheap model's changes a stronger model should keep. It tests a draft's change groups and compares the stronger model finishing from the **full draft**, a **tested subset** or a **clean checkout** ([design](docs/PATCH_HANDOFF.md)).

> [!IMPORTANT]
> **Status, 28 November 2026.** Python evals, the gate and the AgntID path are built and tested with controlled and synthetic data. **No priced model run has happened yet.** The Nasiko screenshots show its mock service. The patch explorer uses an isolated arithmetic fixture. The live AgntID decision and Nasiko approval are pending. Real numbers come with [#57](https://github.com/guglxni/cut-in/issues/57).

<details>
<summary><b>Contents</b></summary>

- [The problem, and how Cut In solves it](#problem-fit)
- [See it](#see-it)
- [UI components](#ui-components)
- [How it works](#how-it-works)
- [Command line](#command-line)
- [Tech stack](#tech-stack)
- [Repository map](#repository-map)
- [Build status](#build-status)
- [Run it locally](#run-it-locally)
- [Work on Cut In](#work-on-cut-in)

</details>

---


<a name="see-it"></a>

## See it

### Demo video

![Animated walkthrough: Sessions, Dataset, Compare and Decision on Nasiko's mock data](docs/evidence/native-ui/walkthrough.gif)

<a href="https://drive.google.com/drive/folders/1G-c3ulF68l9PVMNTALRO_Gddl4csfWfz"><img alt="Open the demo video on Google Drive" src="https://img.shields.io/badge/Open_the_demo_video_on_Google_Drive-EA4335?style=for-the-badge&logo=googledrive&logoColor=white"></a>

The team's demo walkthrough of Cut In. The screens below come from Nasiko's mock service, not from a priced run.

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

**[17-second walkthrough](docs/evidence/native-ui/walkthrough.mp4):** four synthetic sessions, then the dataset, the comparison and the decision. The [capture notes](docs/evidence/native-ui/README.md) explain how it was recorded.

---

<a name="ui-components"></a>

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
| **3. Compare** | **Scoreboard** of each model's overall score, with a progress bar and the best model starred. **Comparison table**: one row per task and a column per model plus *Original* (the session's own work). Each cell shows score / 100, router cost and time. A *builder* model, which helped write or screen the tasks, is marked optimistic. | Python tasks are graded by the pytest parser, which preserves full node IDs and agrees with SWE-bench on the checked pytest 7 and 8 logs. |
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

<a name="how-it-works"></a>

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
| Parse | `evals/src/testlog.rs` | It preserves full node IDs from `pytest -rA` summaries. Captured pytest 7 and 8 outputs are cross-checked against SWE-bench's public parser. |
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

<a name="command-line"></a>

## Command line

`nasiko eval gate`: should a team switch to a cheaper model?

```bash
nasiko eval gate <run-id> --candidate claude-sonnet --reference claude-opus \
  --max-quality-loss 0.05 --min-savings 0.2 --min-tasks 10 --json
```

| Exit | Verdict | When |
| --- | --- | --- |
| `0` | pass | The low end of the paired 95% interval is at least `-max-quality-loss`, and the saving reaches `min-savings` |
| `1` | block | The entire quality interval is below the allowed margin, or measured savings fall below the minimum |
| `2` | insufficient evidence | The run isn't finished, an attempt is ungraded or unpriced, a task is unpaired, there are too few paired tasks, a model name is ambiguous, or the quality interval crosses the allowed margin |

Only first attempts count, paired by task. The gate bounds the difference between candidate-only wins and reference-only wins. For example, suppose both models solve the same eight of ten tasks and the candidate costs half as much. The observed difference is zero, but its 95% interval extends about 35.5 percentage points in either direction. With the default five-point quality margin, the gate returns `quality_inconclusive` (exit 2). A deploy script can stop on either non-zero exit. [Calculation and assumptions](docs/EVAL_MATH.md#native-model-switch)

---

<a name="tech-stack"></a>

## Tech stack

| Layer | Tools | Used for |
| --- | --- | --- |
| **Eval engine** | <img alt="Rust" src="https://img.shields.io/badge/Rust-000000?style=flat-square&logo=rust&logoColor=white"> <img alt="Nasiko evals" src="https://img.shields.io/badge/Nasiko_evals-111827?style=flat-square"> | Python spec detection, the pytest parser, harvest and scope, and `nasiko eval gate` (in Nasiko's own crates) |
| **Native UI** | <img alt="React 19" src="https://img.shields.io/badge/React_19-149ECA?style=flat-square&logo=react&logoColor=white"> <img alt="TanStack" src="https://img.shields.io/badge/TanStack-FF4154?style=flat-square&logo=reactquery&logoColor=white"> <img alt="Tailwind v4" src="https://img.shields.io/badge/Tailwind_v4-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white"> <img alt="shadcn/ui" src="https://img.shields.io/badge/shadcn%2Fui-000000?style=flat-square&logo=shadcnui&logoColor=white"> <img alt="zod" src="https://img.shields.io/badge/zod-3E67B1?style=flat-square&logo=zod&logoColor=white"> <img alt="Vitest" src="https://img.shields.io/badge/Vitest-6E9F18?style=flat-square&logo=vitest&logoColor=white"> | The Evals stepper (Sessions → Dataset → Compare → Decision), mocks and UI tests |
| **Cut In app** | <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white"> <img alt="React" src="https://img.shields.io/badge/React-149ECA?style=flat-square&logo=react&logoColor=white"> <img alt="Vite" src="https://img.shields.io/badge/Vite-646CFF?style=flat-square&logo=vite&logoColor=white"> <img alt="Ajv" src="https://img.shields.io/badge/Ajv-23C8D2?style=flat-square"> | The patch handoff explorer, with schema-checked evidence loading |
| **Services** | <img alt="Python 3.12" src="https://img.shields.io/badge/Python_3.12-3776AB?style=flat-square&logo=python&logoColor=white"> <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white"> <img alt="Pydantic" src="https://img.shields.io/badge/Pydantic-E92063?style=flat-square&logo=pydantic&logoColor=white"> <img alt="SQLite" src="https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white"> <img alt="uv" src="https://img.shields.io/badge/uv-DE5FE9?style=flat-square&logo=uv&logoColor=white"> | Control API, intake, the staging policy gate, the worker, grading and fixtures |
| **Testing** | <img alt="pytest" src="https://img.shields.io/badge/pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white"> <img alt="node --test" src="https://img.shields.io/badge/node_----test-339933?style=flat-square&logo=nodedotjs&logoColor=white"> <img alt="unittest" src="https://img.shields.io/badge/unittest-3776AB?style=flat-square&logo=python&logoColor=white"> | Task qualification, hidden grading and Cut In's own suites |
| **Isolation** | <img alt="Docker" src="https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white"> | No-network, read-only, digest-pinned grading containers |
| **Models and tools** | <img alt="Nasiko Router" src="https://img.shields.io/badge/Nasiko_Router-111827?style=flat-square"> <img alt="MCP" src="https://img.shields.io/badge/MCP-1f2937?style=flat-square"> <img alt="A2A" src="https://img.shields.io/badge/A2A-374151?style=flat-square"> <img alt="AgntID" src="https://img.shields.io/badge/AgntID-6d28d9?style=flat-square"> | Every model call priced by the router; intent-checked tool calls through Nasiko's MCP gateway |
| **Delivery** | <img alt="GitHub Actions" src="https://img.shields.io/badge/GitHub_Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white"> <img alt="Azure ACR" src="https://img.shields.io/badge/Azure_ACR-0078D4?style=flat-square&logo=microsoftazure&logoColor=white"> <img alt="Container Apps" src="https://img.shields.io/badge/Container_Apps-0078D4?style=flat-square&logo=microsoftazure&logoColor=white"> | CI on every PR; build in ACR, deploy by digest, verify the ready revision |

---

<a name="repository-map"></a>

## Repository map

| Path | What lives there |
| --- | --- |
| `apps/web/` | The patch handoff explorer (React, TypeScript, Vite). `src/contracts/` holds the replay schema, its generated types and the evidence loader. |
| `services/control/` | FastAPI control service (`cut_in_control`), plus source intake (`admission.py`), the evidence-gated staging policy (`gate.py`), Codex session import (`codex.py`), intake yield comparison (`yields.py`), backup and smoke checks (`ops.py`), and evidence packaging (`package.py`). |
| `services/worker/` | pytest and `node --test` layouts, sandboxed runners, fresh workspaces, hidden grading, qualification, subset selection, the native baseline and agent runners. |
| `services/tools/` | Booking and notification fixtures, the A2A text pair, the AgntID gateway client, release-review tools and the intent scenario. |
| `contracts/` | Example records for the versioned contracts. |
| `docs/` | Design, protocol, integration and evidence docs. Screenshots are in `docs/evidence/native-ui/`. |
| `nasiko/*` branches | Changes to Nasiko itself. `nasiko/base` is Nasiko `f9ad869`, plus review-only CI commits that never go upstream, plus the reviewed Python and gate work. Unit branches open PRs against it. The [single upstream PR](https://github.com/Nasiko-Labs/nasiko/pull/388) targets Nasiko’s `main`. |

---

<a name="build-status"></a>

## Build status

| Area | State | Links |
| --- | --- | --- |
| App shell, health endpoints, Azure CLI deploy | <img alt="merged" src="https://img.shields.io/badge/merged-2f9e44?style=flat-square"> | [CI-01](https://github.com/guglxni/cut-in/pull/36) |
| Versioned schemas (Python and TypeScript) | <img alt="merged" src="https://img.shields.io/badge/merged-2f9e44?style=flat-square"> | [CI-02](https://github.com/guglxni/cut-in/pull/46) |
| Replay lineage, cursors, staging retries | <img alt="merged" src="https://img.shields.io/badge/merged-2f9e44?style=flat-square"> | [CI-03](https://github.com/guglxni/cut-in/pull/51) |
| Fixtures, intake, private grading | <img alt="merged" src="https://img.shields.io/badge/merged-2f9e44?style=flat-square"> CI runs isolated grading on a controlled case | [#53](https://github.com/guglxni/cut-in/pull/53) · [#52](https://github.com/guglxni/cut-in/pull/52) |
| Python in Nasiko evals: parser, spec, seams, UI language | <img alt="merged" src="https://img.shields.io/badge/merged-2f9e44?style=flat-square"> into `nasiko/base` | [#68](https://github.com/guglxni/cut-in/pull/68) · [#70](https://github.com/guglxni/cut-in/pull/70) · [#72](https://github.com/guglxni/cut-in/pull/72) · [#73](https://github.com/guglxni/cut-in/pull/73) · [#74](https://github.com/guglxni/cut-in/pull/74) · [#78](https://github.com/guglxni/cut-in/pull/78) · [#81](https://github.com/guglxni/cut-in/pull/81) · [#82](https://github.com/guglxni/cut-in/pull/82) |
| `nasiko eval gate` | <img alt="merged" src="https://img.shields.io/badge/merged-2f9e44?style=flat-square"> into `nasiko/base` | [#75](https://github.com/guglxni/cut-in/pull/75) |
| Decision step | <img alt="merged" src="https://img.shields.io/badge/merged-2f9e44?style=flat-square"> into `nasiko/base`, including verified, rejected and all-flaky Python demo cases | [#80](https://github.com/guglxni/cut-in/pull/80) · [#85](https://github.com/guglxni/cut-in/pull/85) |
| AgntID gateway path and guarded switch | <img alt="merged" src="https://img.shields.io/badge/merged-2f9e44?style=flat-square"> Tested with the pinned SDK; no live runtime yet | [#77](https://github.com/guglxni/cut-in/pull/77) · [#79](https://github.com/guglxni/cut-in/pull/79) |
| Nasiko Router preflight and settled usage | <img alt="merged" src="https://img.shields.io/badge/merged-2f9e44?style=flat-square"> Tested offline; a paid workspace is pending | [CI-07](https://github.com/guglxni/cut-in/pull/47) |
| Azure staging CI/CD | <img alt="configured workflow" src="https://img.shields.io/badge/workflow_ready-1971c2?style=flat-square"> The workflow builds in ACR, deploys by digest and checks the ready revision over HTTP. Staging configuration is pending. | [Workflow](.github/workflows/ci.yml) · [Runbook](docs/AZURE_DEPLOYMENT.md) |
| **Real priced results** | <img alt="pending" src="https://img.shields.io/badge/pending-c92a2a?style=flat-square"> Needs an authorized Nasiko workspace, consented Python sessions and two priced Router models | [#57](https://github.com/guglxni/cut-in/issues/57) · [CI-09](https://github.com/guglxni/cut-in/issues/9) · [CI-25](https://github.com/guglxni/cut-in/issues/25) |
| Docs: README, screenshots, walkthrough | <img alt="merged" src="https://img.shields.io/badge/merged-2f9e44?style=flat-square"> | [#84](https://github.com/guglxni/cut-in/pull/84) · [#86](https://github.com/guglxni/cut-in/pull/86) · [#87](https://github.com/guglxni/cut-in/pull/87) · [#88](https://github.com/guglxni/cut-in/pull/88) · [#89](https://github.com/guglxni/cut-in/pull/89) |
| Single upstream contribution to `Nasiko-Labs/nasiko` | <img alt="submitted" src="https://img.shields.io/badge/submitted-8250df?style=flat-square"> Python replay, the paired switch decision and the AgntID MCP promotion example. Maintainer review is pending. | [Nasiko PR #388](https://github.com/Nasiko-Labs/nasiko/pull/388) · [Scope issue #386](https://github.com/Nasiko-Labs/nasiko/issues/386) |

[Open issues](https://github.com/guglxni/cut-in/issues) · [Delivery plan](PLAN.md) · [Unit index](planning/README.md) · [Review evidence](docs/security-review.md)

---

<a name="run-it-locally"></a>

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

`nasiko/base` has Python support, `nasiko eval gate` and the Decision step. [#85](https://github.com/guglxni/cut-in/pull/85) adds more Python demo cases to the mock data.

GitHub Actions checks every PR. On `main`, the Azure job builds the tested commit in ACR and verifies the exact image digest on the ready Container Apps revision ([runbook](docs/AZURE_DEPLOYMENT.md)).

---

<a name="work-on-cut-in"></a>

## Work on Cut In

| Task | Read |
| --- | --- |
| Understand the scope | [PRD](prd.md) · [requirements](REQUIREMENTS.md) · [research](docs/RESEARCH.md) |
| Extend Nasiko replay | [Pinned upstreams](docs/INTEGRATIONS.md) · [pytest qualification](docs/CODING_EVALS.md) · [API contract](docs/API_CONTRACT.md) |
| Pick an issue | [Agent instructions](AGENTS.md) · [AI-DLC](docs/AIDLC.md) · [GitHub workflow](docs/GITHUB_WORKFLOW.md) |
| Prepare evidence and the demo | [Operations](docs/OPERATIONS.md) · [submission](docs/SUBMISSION.md) · [three-minute demo](docs/DEMO.md) |

**Rules.** Every model call goes through the Nasiko Router. Keep provider credentials, raw sessions and hidden grading artifacts out of git. Grading runs without network. One case can demonstrate the mechanism but never justifies a general rollout.
