# Cut In product requirements

Status: inception baseline for review. Implementation and measured outcomes are tracked independently.

## Product decision

Teams need to know whether a cheaper model can act reliably on their own work and where a policy or code change can make a cheaper configuration viable. Cut In turns completed work into reproducible replays and ties each release verdict to actual costs and concrete failures.

The primary product is a browser replay bench for deployed voice agents. The secondary product is a coding replay adapter for the software that handles their actions. Both feed one evidence report and release gate. A conversation and commit share provenance when a source independently links them.

## Users

| User | Job | Proof |
| --- | --- | --- |
| Agent engineer | Debug a correction that arrived during a write | Pin the first observed violation to a tool event, playback cue, or state diff |
| Platform owner | Evaluate a cheaper model or an agent version | Matched attempts, priced traces, resolution rates and a machine-readable decision |
| Security operator | Verify an action stayed in authorized scope | Attempted parameters, actual policy decision, and resulting fixture rows |
| Maintainer | Verify that an implementation fix addresses a real regression | A pinned base commit, hidden regression, independent grade and evidence links |

## Core journey

1. Import an authorized record of actual work. Preserve provenance, historical constraints, visible history and a reconstructable tool state. Reject ambiguous, incomplete or sensitive cases that cannot be safely replayed.
2. Play the live voice agent. The user interrupts during speech with a scoped correction. ElevenLabs stops the in-progress reply and produces the finalized correction. The application records these as separate events.
3. Place that correction before or after the commit checkpoint. Fork the historical prefix and execute fresh actions against independent fixture namespaces.
4. Compare event order, inputs, state changes, delivered speech evidence, resolution and cost. A correct terminal state can still contain an invalid intermediate write or an early confirmation.
5. Open a specific failed assertion from the report. If evidence connects to an implementation defect, extract a regression and verify it against real base/fixed commits.
6. Request promotion against exact immutable version, model, policy and dataset identifiers. The release gate can retain the current configuration and return the failed assertion with its evidence.

The hero demo uses an illustrative workshop booking and a still-valid notification requirement. Actual benchmark cases come from genuine work. The supplied stage correction becomes a derived stress case.

## Milestones and scope

| Milestone | Outcome |
| --- | --- |
| M1 Foundation | Reproducible bootstrap, sandboxed tool fixtures, event order, honest dataset admission |
| M2 Voice replay | ElevenLabs live interruption, deterministic before/after anchors, fresh Nasiko A2A replays with two priced pinned models |
| M3 Policy and release | Parameter-bound AgntID decisions, approval and compensation, report, functional release gate and staging demonstration |
| M4 Coding expansion | Python/pytest tasks derived from real commits, Codex import, audited link yield, second coding harness |
| M5 Research extensions | Repeat reliability, controlled audio comparisons, selective escalation and robust release operations |

The complete scope is M1–M5. The event vertical slice is M1–M3 with as many measured coding extensions as are ready. Itemized roadmap status lives in [PLAN.md](PLAN.md).

## Coverage of the organizer brief

| Direction | Cut In deliverable | Evidence required |
| --- | --- | --- |
| More languages | Python/pytest environment, test patch separation, stable test IDs | At least one real commit passes base/fixed qualification and runs end to end |
| More session sources | Codex events and authorized ElevenLabs records | A provenance-linked case from each claimed source |
| More replay agents | Aider adapter beside OpenCode | Matched same-model runs on the same real tasks, pinned harness versions |
| More usable tasks | Admission review and evidence-based link recovery | Before/after eligibility counts, audited newly accepted matches, exclusions |
| Evals for deployed agents | Historical A2A replays and phase-specific interruption cases | Priced runs, hidden state and event assertions, trace mapping |
| Better reports | Data quality, paired results, cost, repeat reliability, failure evidence and release verdict | Export linked to real attempts, with uncertainty and blocked promotion evidence |

The rubric weights reach 25%, trustworthy results 25%, real numbers 20%, engineering quality 20%, and clarity 10%. A report includes sources, accepted cases, resolved rate, cost per task and a conclusion supported by the sample. The brief allows a standalone repo that runs against Nasiko. The upstream PR is a preferred outcome for useful isolated extensions.

## Acceptance

- A user can reproduce one allowed local sandbox run from the docs.
- A real user interruption produces a committed utterance reference and two replayable forks.
- Cheap and premium candidates run the same authenticated input through Nasiko with observed model identity and priced usage.
- Hidden grading detects a forbidden intermediate write even if final state is repaired.
- The policy boundary records an authorized current action and a rejected candidate outside the active scope. App state remains protected independently.
- Reports include rejected inputs, unpriced attempts, scope, outcomes, and evidence URLs.
- A failing or insufficient-evidence release leaves the active staging configuration unchanged.
- Every additional direction is credited only after its acceptance evidence has landed.

## Constraints and decision ownership

- Browser-only experience and local or staged replay environment. The terminal is for developers.
- All evaluated LLM calls, including rewrites, reviewers and any semantic grader, go through the Nasiko LLM Router.
- Confirm the organizer's treatment of speech processing and optional hosted model-backed evaluators before including them in the official run.
- Source provenance, privacy and grading scope are reviewer decisions. A spoken request may supply a proposal. Authentication, written policy and transaction preconditions determine authority.
- Do not publish private traces, recordings or exact hidden test contents. Keep personal sample data out of repositories and issue comments.
- The Nasiko brief says submission code is written during the event. AgntID participation is individual. Shared submission eligibility remains an organizer decision.

## Success signals

Minimum evidence is a priced paired run on authentic work and one reproducible blocked release. Broader success is the measured set of new teams, repositories, workflows and harnesses reached, plus a useful per-class recommendation with honest uncertainty. The benchmark reports outcomes after running. It has no target savings claim before measurement.

See [requirements](REQUIREMENTS.md), [architecture](architecture.md), [experiment protocol](docs/EXPERIMENT_PROTOCOL.md), and [submission checklist](docs/SUBMISSION.md).
