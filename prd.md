# Cut In product requirements

Cut In answers a concrete release question for teams using coding agents. Which parts of a repair should a cheaper model do, and when should a stronger model take over? Cut In extends Nasiko replay to Python repositories and measures whether the successor inherits the full draft, a tested subset, or clean code.

## Product and user

An engineering lead selects a repository, an eligible set of completed fixes, and two priced Nasiko Router configurations. Cut In shows how many source records became runnable tasks, where each model won or lost, cost per task, and whether the candidate clears a predeclared release threshold. The maintainer can drill from a decision to the task's public provenance and the failed requirement class.

The first user is a Python maintainer with a pytest project and completed fixes. A public Python repository's genuine fix-and-test history is a valid first corpus. Session-backed cases link the session to the commit. History-only cases declare that source and report scanned commits in their own denominator. Synthetic samples test the pipeline and are excluded from headline results.

## Showcase

A judge selects a real partial patch, toggles a change group, and compares the observed behavior of its patch variants. The test matrix shows which changes fix a visible reproduction and which risk existing behavior. Reveal the same stronger model's continuations from the full patch, the selected subset, and a clean base. Report independent hidden grades and settled charges. Use the staging gate to hold or apply an exact policy with adequate evidence.

The demo uses a browser and terminal. Recorded real runs power the branch comparison. Label a fresh probe with its own run ID. If no valid subset was recovered, show why and use the real paired model report as the submission baseline. [Demo script](docs/DEMO.md) · [Handoff specification](docs/PATCH_HANDOFF.md)

## Core journey

1. **Admit.** Select eligible real work. Record source rights, base and fix commits, input provenance, and a reason for every rejection. Separate test changes from the implementation. Produce an issue from source-visible behavior and review it for replayability and leakage.
2. **Qualify.** Run each hidden test suite repeatedly on the base and fixed snapshots in separate restricted containers. Retain stable FAIL_TO_PASS and PASS_TO_PASS tests. Freeze the task, image, runner, budget and grader manifest before candidate execution.
3. **Replay.** Submit the same case set, runner and budget to two priced configurations through the Nasiko LLM Router. Record observed model identity and actual settled price rows linked to each attempt.
4. **Grade.** Apply the candidate patch to a clean base plus the private test overlay in a fresh no-network container. Require all retained assertions. Distinguish a valid behavioral failure from an unusable execution or missing cost.
5. **Decide.** Compare complete paired evidence, summarize failures by class, and show sample limitations. Evaluate a frozen policy for the exact model, corpus and configuration. Stage a change through compare-and-set with an audit record.

A handoff trial extends steps 3–5. Save the cheap draft at a bounded attempt boundary, apply controlled change subsets against the clean base, and choose using only the frozen visible probes. Evaluate the alternative starting states with one identical premium config. [Handoff specification](docs/PATCH_HANDOFF.md)

## Organizer alignment

| Organizer direction | Delivery plan | Evidence |
| --- | --- | --- |
| More languages | Core Python and pytest adapter, supported layout stated explicitly. Probe npm test support after the core. | Real Python fix and tests through admission, gate, replay and grading |
| Better reports | Core paired report and release gate with a handoff evidence view. | Paired report, actual Router charges, saved decision and unchanged pointer for a blocked switch |
| More session sources | Extend Nasiko's source adapter for one supported Codex schema after the core. OpenCode ingestion follows only if justified. | Real consented source to exact commit, redaction and negative controls |
| More replay agents | Compare Aider and the existing OpenCode runner on the same observed model and cases. | Controlled runner comparison with identical grading and price accounting |
| More usable tasks | Measure a linkage or screening improvement on the same frozen candidate pool. | Admission funnel, manually reviewed additions, false admission checks |
| Deployed agents | Optional separate track for text A2A conversation replays using a safe fixture and Nasiko native controls. | Real eligible interaction, frozen expected outcome, fresh run and paired Router prices |

## Acceptance

- A documented public commit or consented session produces a qualified Python task and two actual routed candidate attempts with fresh grading.
- A public patch, hidden-test overlay, rubric and evidence references have separate access paths. Candidate execution cannot read the fix or hidden tests. Grader execution has zero network.
- The report includes source and task counts, eligible pair counts, resolved rates, cost per task per model, exact denominators, and one concise conclusion supported by the run.
- The showcase records an actual cheap draft, visible probe matrix and three matched premium continuations for one eligible real case. Broader economics require a frozen cohort and predeclared thresholds.
- Incomplete price, model mismatch and out-of-scope evidence are visible and block promotion. The gate records the current and proposed configs, policy digest, evidence digest, reasons and resulting pointer revision.
- Reproducible instructions, a three-minute-or-shorter recording and a one-page submission are available for the exact recorded run.

Only the supplied Talk-N-Ops problem statement governs scope and judging. Write submission code during the event. Declare existing upstream libraries and which work was done when. All model calls, including rewriting and reviewer calls, use Nasiko Router. Output and report sharing require reviewed data rights. A single-case smoke establishes plumbing. Comparative recommendations need documented support and explicit uncertainty. [Requirements](REQUIREMENTS.md) · [Experiment protocol](docs/EXPERIMENT_PROTOCOL.md) · [Delivery plan](PLAN.md)
