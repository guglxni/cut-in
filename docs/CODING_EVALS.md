# Native coding replay expansion

This path extends Nasiko's code evaluation while keeping it separate from the deployed voice cohort. Start with one real commit and one harness. Each additional adapter has a measured exit requirement.

## New environment support

1. Use the pinned Nasiko checkout in [integration setup](INTEGRATIONS.md). Inspect `evals/src/spec.rs`, `harvest.rs`, `patch.rs`, `gate.rs`, `testlog.rs`, `runtime/src/batch.rs`, and `server/src/evals/attempt.rs`.
2. Select a real public Python issue and landed commit with an independently runnable regression. Record repository, base revision, fixed revision, exact Python and pytest versions, test layout and dependencies. Begin with one documented Python layout. Keep Rust behavior under regression checks.
3. Set up build-time dependencies with controlled egress and pin them in the task image. Separate test changes from code changes while harvesting. Keep hidden tests out of the replay image, its build context and working tree.
4. Derive stable pytest IDs. Verify each added regression fails before the fix and passes after it. Keep pre-existing PASS_TO_PASS outcomes. Rerun qualification to identify flaky tests. Reject tests relying on hidden policy or unavailable networks. Reject unrelated test changes that cannot grade the actual fix.
5. Candidate receives base checkout and visible problem statement only. Export candidate patch and grader artifacts independently. Grade in a fresh offline container and verify model identity and costs before declaring the comparison.

## Additional session source

The pinned native evaluator limits eligibility to Claude in `server/src/evals/sessions.rs`, while `evals/src/session/coding_events.rs` accepts normalized event payloads. Trace the actual Codex event producer, repository resolution, file edits and role handling. Use authorized sessions and verify metadata through the same public adapter. Version source normalization. Preserve explicit no-content and wrong-repo states.

Do not widen linkage windows without evidence. Use time order, branch, actor scope, repository and edit overlap as candidate evidence. A reviewer confirms questionable cases. Report the same labeled cohort before and after changes, including exclusions and any false links.

## Additional runtime harness

OpenCode's command shape, config, event export and timeout are currently embedded in the native runner. Keep the current adapter as control. Aider is the proposed second runner. Point its OpenAI-compatible endpoint at the Nasiko Router path using the same per-attempt credentials. Check candidate config, output alias and logs. Prevent secondary model calls outside that route. Verify actual runner package and image digests, tool budget, turn limit, allowed network and policy for both arms.

Compare on an identical real base commit and request under the **same model** before varying models. Use the same independent grader and report patch validity, exact check outcomes, timeouts, and total router cost for both harnesses. A successful runtime smoke without a graded task does not satisfy this direction.

## Tying a voice failure to code

A new pytest test can encode the event invariant behind a real incident. Qualify it against an independently linked original and fixed commit, then use it as a hidden gate for candidate patches. Link the incident and code case with evidence; avoid rewriting history or treating a stage fixture as a public historical commit.

## Upstream PR verification

Use the upstream repository contribution guide. Run `cargo fmt --all -- --check`, `cargo check`, `cargo clippy -- -D warnings` and affected tests in the actual native workspace. Confirm relevant targets or repository-prescribed flags against its CI. Attach eligible task counts, exact model identities, real priced conclusions, and the minimum reproducible example. Upstream release and submission require maintainer authorization.

[Reference code and clones](INTEGRATIONS.md) · [Protocol](EXPERIMENT_PROTOCOL.md) · [Nasiko replay docs](https://github.com/Nasiko-Labs/nasiko/blob/main/docs/EVALS.md)
