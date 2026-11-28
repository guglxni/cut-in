# Talk-N-Ops submission

The supplied organizer document is the authoritative brief. Deliver the following.

- **Repository or PR.** Prefer a focused pull request against Nasiko for the reusable adapter. A fork or a standalone repository is acceptable if it runs against Nasiko. Provide exact commits, tool versions, checks and reproduction commands.
- **Real results.** Include source counts and types, linked and qualified counts, attempts, the resolved rate and actual Router cost per task for each model. Identify the observed models, corpus revision, coverage, missing evidence and sample limitations. Give one evidence-backed conclusion.
- **Demo.** Three minutes or less, from real source work to report and staging decision.
- **One page.** State the chosen direction and changes, how grading prevents leakage and handles flakiness, what still fails and any limits on replication.

| Criterion | Weight | Submission evidence |
| --- | --- | --- |
| Reach | 25% | Supported Python layout and real qualification, plus only demonstrated extensions |
| Trustworthy results | 25% | Frozen hidden grader, independent containers, stable tests and honest uncertainty |
| Real numbers | 20% | Two actual priced models on reported source work and auditable denominators |
| Engineering quality | 20% | Tests, clean implementation, README run, strict Rust checks for upstream code |
| Demo and clarity | 10% | Short source-to-report walkthrough with accessible evidence |

Bonus proof can include a rejected harmful switch and a surprising measured slice. Use event-authored code, authorized sources and approved sharing. Keep unpublished session data and provider secrets private. Upstream Nasiko contributions use Apache-2.0. [Demo](DEMO.md) · [Evaluation protocol](EXPERIMENT_PROTOCOL.md)
