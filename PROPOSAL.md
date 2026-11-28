# Cut In proposal

## Problem and contribution

A transcript can say a voice agent handled a correction well while a pending write commits the old request. A final-state test can also miss a transient wrong write or a misleading confirmation. Cut In gives operators an inspectable replay across a consequential boundary and turns the outcome into evidence for model and code releases.

The test is grounded in real work. The user adds a derivative spoken correction at a recorded checkpoint; the application stages an independent continuation and grades action history, final state, authorization and playback. Cheap and premium models compare end to end through Nasiko. A subsequent cost experiment evaluates a policy that uses the premium model selectively at revised writes.

## Why this fits

Talk-N-Ops gives the highest weight to reach, trustworthy results and real data. The workflow brings deployed conversational agents into Nasiko's eval scope. Reviewable provenance, deterministic assertions and router receipts back the result. Native Codex, pytest and second-harness adapters expand reach when their observed results are ready.

AgntID's real-world use case category fits one meaningful boundary. A valid call can write the current proposal. A stale or out-of-scope proposal is rejected in the sandbox. A real audit event explains the authorization outcome and a state log proves what happened. Both presentations use the same product and authorized fixture infrastructure.

## Alternatives

| Option | Strength | What Cut In needs |
| --- | --- | --- |
| Plain model leaderboard | Fast to demonstrate | No action-time correctness or state recovery evaluation |
| Voice application with no eval layer | Visually clear | No controlled comparison or historical task evidence |
| Reuse the full research harness | Lots of coverage | Event-day integration depends on provider, licensing, and counterfactual adapters |
| Stage before/after replay and share grading | One judge interaction yields a meaningful test | Requires explicit state checkpoints and protected writes |

The design uses the last path. Research adaptation and exact limitations are in [docs/RESEARCH.md](docs/RESEARCH.md). See [architecture](architecture.md) and the [experiment protocol](docs/EXPERIMENT_PROTOCOL.md).

## Demo outcome

A judge's recorded correction can move across Commit. Both branches may end in the same state. The ordered writes and playback show whether the path was correct. A staging release gate links to the exact evidence behind a rollout block, a qualified candidate, or insufficient evidence.
