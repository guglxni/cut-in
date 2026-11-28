# Cut In product requirements

Cut In answers a concrete release question for teams using coding agents. Which model can we afford to ship on changes drawn from our own repository? It extends Nasiko's private replay evaluation to Python repositories and adds a report that can reject a risky model switch.

## Product and user

An engineering lead selects a repository, an eligible set of completed fixes, and two priced Nasiko Router configurations. Cut In shows how many source records became runnable tasks, where each model won or lost, cost per task, and whether the candidate clears a predeclared release threshold. The maintainer can drill from a decision to the task's public provenance and the failed requirement class.

The first user is a Python maintainer with a pytest project and completed fixes. A public Python repository's genuine fix-and-test history is a valid first corpus. Session-backed cases link the session to the commit. History-only cases declare that source and report scanned commits in their own denominator. Synthetic samples test the pipeline and are excluded from headline results.

## Showcase

A judge picks a real task family and moves the candidate to staging. The report changes from the aggregate savings view to the paired losses for that family. Selecting a loss opens the exact grading verdict and priced Router trace references. A policy check rejects an evidence-backed unsafe switch and shows that the active config stayed the same. If the candidate passes the real threshold, a separately labeled negative control demonstrates rejection with incomplete or mismatched evidence.

The demo uses a browser and terminal. It starts at admitted source work and ends at a measured release decision. Recorded completed runs can power the interactive views. Any fresh smoke is labeled with its own run ID. [Demo script](docs/DEMO.md)

## Core journey

1. **Admit.** Select eligible real work. Record source rights, base and fix commits, input provenance, and a reason for every rejection. Separate test changes from the implementation. Produce an issue from source-visible behavior and review it for replayability and leakage.
2. **Qualify.** Run each hidden test suite repeatedly on the base and fixed snapshots in separate restricted containers. Retain stable FAIL_TO_PASS and PASS_TO_PASS tests. Freeze the task, image, runner, budget and grader manifest before candidate execution.
3. **Replay.** Submit the same case set, runner and budget to two priced configurations through the Nasiko LLM Router. Record observed model identity and actual settled price rows linked to each attempt.
4. **Grade.** Apply the candidate patch to a clean base plus the private test overlay in a fresh no-network container. Require all retained assertions. Distinguish a valid behavioral failure from an unusable execution or missing cost.
5. **Decide.** Compare complete paired evidence, summarize failures by class, and show sample limitations. Evaluate a frozen policy for the exact model, corpus and configuration. Stage a change through compare-and-set with an audit record.

## Organizer alignment

| Organizer direction | Delivery plan | Evidence |
| --- | --- | --- |
| More languages | Core Python and pytest adapter, supported layout stated explicitly. Probe npm test support after the core. | Real Python fix and tests through admission, gate, replay and grading |
| Better reports | Core model comparison, loss drill-down, cost evidence and release gate. | Paired report, actual Router charges, saved decision and unchanged pointer for a blocked switch |
| More session sources | Extend Nasiko's source adapter for one supported Codex schema after the core. OpenCode ingestion follows only if justified. | Real consented source to exact commit, redaction and negative controls |
| More replay agents | Compare Aider and the existing OpenCode runner on the same observed model and cases. | Controlled runner comparison with identical grading and price accounting |
| More usable tasks | Measure a linkage or screening improvement on the same frozen candidate pool. | Admission funnel, manually reviewed additions, false admission checks |
| Deployed agents | Optional separate track for text A2A conversation replays using a safe fixture and Nasiko native controls. | Real eligible interaction, frozen expected outcome, fresh run and paired Router prices |

## Acceptance

- A documented public commit or consented session produces a qualified Python task and two actual routed candidate attempts with fresh grading.
- A public patch, hidden-test overlay, rubric and evidence references have separate access paths. Candidate execution cannot read the fix or hidden tests. Grader execution has zero network.
- The report includes source and task counts, eligible pair counts, resolved rates, cost per task per model, exact denominators, and one concise conclusion supported by the run.
- Incomplete price, model mismatch and out-of-scope evidence are visible and block promotion. The gate records the current and proposed configs, policy digest, evidence digest, reasons and resulting pointer revision.
- Reproducible instructions, a three-minute-or-shorter recording and a one-page submission are available for the exact recorded run.

Only the supplied Talk-N-Ops problem statement governs scope and judging. Write submission code during the event. Declare existing upstream libraries and which work was done when. All model calls, including rewriting and reviewer calls, use Nasiko Router. Output and report sharing require reviewed data rights. A single-case smoke establishes plumbing. Comparative recommendations need documented support and explicit uncertainty. [Requirements](REQUIREMENTS.md) · [Experiment protocol](docs/EXPERIMENT_PROTOCOL.md) · [Delivery plan](PLAN.md)
