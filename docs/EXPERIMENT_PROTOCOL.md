# Experiment protocol

## Admission and freeze

Record the allowed source, source type, rights, linkage method, base/fix commit or agent version, candidate-visible prompt and snapshot. Approve a real source before benchmarking. Keep ambiguous, redacted-away and unsupported records in the funnel with a reason. Dedicated synthetic cases provide positive and negative controls. Keep them out of real cohort metrics.

Freeze corpus membership, source cluster, language, test classification, hidden overlay digest, runner version, image, constraints, configs, cache policy, time/turn budget and decision thresholds. Split development/holdout by source cluster before choosing a switch rule. Candidate-side tools see only approved visible artifacts.

## Qualification and replay

1. Repeatedly build and test clean base, base plus hidden overlay, and fixed state plus overlay under controlled dependencies. Retain observed stable FAIL_TO_PASS and PASS_TO_PASS checks. Record invalid or inconsistent gate results. Drop uncertain cases or isolate a documented unstable check under the frozen policy.
2. Check candidate output patch handling separately from grading. Verify model traffic passes only through Nasiko Router. Run candidate grading in new network-disabled containers and record the policy. Prove an empty/bad patch fails and the correct fix passes. Synthetic tests verify parser, ID, leak and retry behavior.
3. Verify both priced configs and effective model identity with actual Router evidence. Use paired case inputs and budgets. Keep attempt workdirs, streams and manifests separate. Capture terminal grade, reason and artifact pointers.
4. Reconcile unique priced rows for each attempt and all model calls. Timeout on unsettled evidence with an explicit unavailable status. Build complete paired tables and classify fallout. [Math](EVAL_MATH.md)
5. Evaluate the staging verdict on the same evidence. Exercise policy denial, missing evidence, stale pointer and one valid transition on a local reference/staging target. Confirm pointer state before and after. Preserve confidential grader outputs.

## Follow-on comparisons

For a second runner, lock the same actual model and case envelope. For classification or escalation, freeze allowed routing-time signals and compare always-reference, always-candidate and escalation on held-out clusters. Include all verification charges. For the text A2A track, freeze its independent expected effects and access scopes. Report deployed-agent outcomes as a distinct cohort.

## Evidence package

Export intake funnel, frozen config/corpus identity, qualification and candidate run IDs, exact priced evidence and run command versions. Include paired counts, confidence method, invalid/missing counts, comparison scope, and current/previous staging revision. Share reviewed redacted logs only. Report a smoke as a smoke and leave unexecuted stages pending.

[PRD](../prd.md) · [Python replay](CODING_EVALS.md) · [Submission](SUBMISSION.md)
