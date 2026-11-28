# Requirements and evidence

Requirement IDs are stable references across issues, PRs, test cases and review artifacts. Checkboxes here describe required behavior, not completion status.

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| R-01 | Accept authentic cleared work with immutable provenance, transcript prefix, scope and reconstructable state | Imported real case with source lineage and reviewer ruling; report includes exclusions |
| R-02 | Order application events, deduplicate retries, isolate attempts and keep artifacts immutable | Transaction, retry and cross-run tests; checkout reset proven |
| R-03 | Accept a real spoken correction via ElevenLabs and align playback to the event timeline | Browser smoke run, committed transcript event, interrupt/end marker, accessibility controls |
| R-04 | Fork before and after a deterministic write checkpoint, preserving intact obligations | Paired fixtures and ordered diffs; missing checkpoint status test |
| R-05 | Execute fresh A2A replays with matched pinned and priced models through Nasiko Router | Two price-bearing attempts against the same frozen case; observed model identity and source trace |
| R-06 | Evaluate typed AgntID tool decisions, exact-argument binding and true written effects | Current allowed proposal, disallowed stale/out-of-scope proposal, policy decision IDs and fixture log |
| R-07 | Guard mutations with scope, revision, resource version, approval and idempotency | Stale approval, concurrent writer, duplicate write, repeat notification and fail-closed tests |
| R-08 | Perform post-commit recovery without deleting evidence | Original event plus independently approved compensation; unresolved irreversible effect case |
| R-09 | Hide grader expectations and grade durable outcomes, side effects, unchanged obligations and user-facing claims | Gold fixture, negative controls, rejection of leakage, per-assertion event links |
| R-10 | Compute actual costs and paired quality, yield, repeat reliability and uncertainty | Reconciled cost records, correct pass-hat-k cases, missing cost notes, paired report export |
| R-11 | Gate precisely identified staging releases and keep the active release unchanged on a block | Actual failed promotion run and unchanged pointer; compare-and-set conflict test |
| R-12 | Add reproducible Python/pytest coding replay against real source commits | FAIL_TO_PASS plus PASS_TO_PASS gates on real base/fix; offline independent grader |
| R-13 | Admit sessions from Codex and ElevenAgents with traceable and privacy-reviewed data | Actual eligible record per claimed source, duplicates rejected, missing required metadata tracked |
| R-14 | Compare Aider and OpenCode with matching task, model and bounds | Candidate patch runs plus grader and complete cost evidence; same-model comparison |
| R-15 | Improve measured link/screen yield safely | Before/after funnel and manual audit of new admissions against frozen samples |
| R-16 | Benchmark phase-triggered escalation with identical safety controls | Paired always-cheap/premium/escalation arms, all invocation cost, latency, coverage limits |
| R-17 | Support comparable text and controlled audio variants | Fixed script/audio hashes, committed-entity comparison, playback metrics kept apart from text results |
| R-18 | Make product reproducible and operationally diagnosable | Repeatable setup, documented rollback, separately versioned migrations and data retention behavior |
| R-19 | Meet Talk-N-Ops and AgntID presentation/evidence requirements | Reproducible report, one-pager, 3-minute demo and approved sharing decision |
| R-20 | Track implementation through scoped AI-DLC Units and human-reviewed PRs | GitHub dependency graph, acceptance evidence and stage traceability per Unit |

## Nonfunctional requirements

- **Isolation.** Every attempt has fresh fixture state, scoped credentials and a visible resource budget. Only the selected sandbox and permitted internal endpoints are reachable.
- **Correctness.** The action log and fixture state commit together. Request retries are idempotent. Provider callbacks may be duplicated or reordered.
- **Latency.** Live interaction is responsive and keeps reading status while a run proceeds. Measure speech-stop latency on one clock and action latency on the authoritative service's clock. Set target budgets after the first measured smoke run.
- **Reproducibility.** Store runner/adaptor versions, exact immutable inputs and policy/rubric hashes. Freeze grading before candidate runs. Block release on critical regression, unknown pricing required for the comparison, or reproduction failure that invalidates the evidence.
- **Accessibility.** Every drag action has explicit before/after buttons. Captions and event labels convey state independent of color. Reduced motion and keyboard focus order are testable.
- **Privacy.** No real conversation, audio, secrets, hidden data, or raw provider logs in GitHub. Bind artifacts and sessions to authorized tenant/project identity. Provide retention and deletion evidence.
- **Availability.** A dependency failure is visible and does not silently change model, policy or grading mode.

[Product scope](prd.md) · [Acceptance protocol](docs/EXPERIMENT_PROTOCOL.md) · [GitHub workflow](docs/GITHUB_WORKFLOW.md)
