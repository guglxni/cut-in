# Python replay implementation

## Source and qualification path

1. Inspect the pinned repo and choose a supported project layout. Start with a single installable Python project, one explicit pytest root and locked dependencies. Record interpreter, build command, pytest invocation, version, test patterns and resource limits. Reject ambiguous multi-root layouts and unclassified mixed changes.
2. Admit a real merged fix and its regression-test change. Record commit ancestry and provenance, including a session link when consented. Split implementation and test changes deterministically. Handle shared helpers explicitly. Reject empty behavioral test additions and changes which modify the framework needed by the grader unless that layout is intentionally supported.
3. Derive a task prompt from issue or session behavior. Strip future commit messages, patch text, hidden test names and expected results. Screen for clarity, test validity, source license and leak paths. Model review runs through the Router and can be overridden by recorded human review.
4. Build an image with pinned dependencies and test tools. Verify collection with explicit commands. Normalize pytest node IDs without collapsing parameter variants. Inspect exit codes, missing IDs, timeout and infrastructure failures. Prefer stable machine-readable reports or a parser validated against fixtures.
5. Gate the base, base with hidden overlay, and fixed state with the overlay. Repeat runs in fresh containers using the same predeclared policy. Identify stable FAIL_TO_PASS (unfixed fails, fixed passes) and PASS_TO_PASS (stable base and fix passes). Reject cases with zero stable regression signal or unsafe/invalid overlays.
6. Keep the candidate workspace on a stripped base snapshot with no future history, overlay, fix or grader labels. Allowed model traffic goes only to Nasiko Router. Capture patch output and effective runner/model identity. Grade in a separate no-network container, strip candidate test edits according to the documented policy, and require every retained test.
7. Reconcile settled attempt prices. Preserve per-stage failures and results. Freeze the cases and gate tests before selecting a useful pilot result.

## Handoff-specific qualification

Freeze a small visible suite from the reported issue and existing preservation tests. It is used for controlled subset search and is separate from the private grader overlay. Reproduce the pre-fix failures and passes independently and record unstable or overlapping checks. Sanitize the draft, group it by the approved rule, and materialize variants from the canonical base in fresh workdirs. Require fingerprints of applied groups, test definitions and outcomes.

For the successor, apply the chosen initial patch before starting a fresh OpenCode run. Capture the final net patch against the untouched base, including inherited changes. The private grader always uses that base and the same prequalified hidden overlay. Record cold cache or consistent cache policy, exact command, boundaries, invalid variant reasons and distinct cost lineage. [Handoff specification](PATCH_HANDOFF.md)

## Coverage and negative controls

Exercise missing prerequisites, failed collection, no-test fixes, flaky tests, mixed test/implementation changes, duplicate cases, missing data rights, patches that fail to apply, candidate test edits, invalid or absent prices and unexpected resolved model. Keep synthetic controls separately from the real comparison. A second tooling adapter needs its own golden fixtures and proof across the whole path.

## Additional adapters

A Codex source adapter records consent, format version, repository and timing, and exact/ambiguous linkage. An Aider adapter uses the same observed model, dataset, context and limits as OpenCode. Compare compatibility, failures, actual costs and resolved outcomes. A JavaScript or TypeScript adapter starts with one named runner and one locked project shape. All extensions share the report contracts and preserve their own denominators.

[Requirements](../REQUIREMENTS.md) · [Native source pointers](INTEGRATIONS.md) · [Experiment protocol](EXPERIMENT_PROTOCOL.md)
