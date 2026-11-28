# Evaluation mathematics and decision rules

This specification defines reporting calculations. Numerical examples are illustrations, not Cut In results.

## Units of analysis

Use a source case as the independent unit. Repeated attempts and timing forks sharing that case stay in its cluster. A matched experiment uses the same admissible case, checkpoint, authorized inputs and fixture revision for each arm. Full historical replays, derived checkpoint trials, public borrowed benchmarks, and audio evidence are reported with their own populations.

Let c index source cases, a the arm, h the checkpoint, and r the repeat. A fully observed execution grade Y(c,a,h,r) is 1 when it completes all mandatory checks and 0 for an observed task failure. Record infrastructure invalidity and missing instrumentation separately. A workflow that cannot reach a required checkpoint during a full evaluation is a task failure, according to frozen eligibility rules. Publish exclusion reasons and counts per arm and denominator for every rate.

## Quality scores

- **Resolution rate.** Resolved graded attempts divided by graded attempts. Also include solved source cases under the declared aggregation rule, raw counts and the number of repeats. Distinguish data coverage from quality.
- **Paired difference.** For one case outcome per arm, compute delta as mean(Y_candidate − Y_baseline). Disclose both directions of disagreement rather than inferring significance from overlapping individual error bars.
- **Baseline match.** Number of baseline-passing cases also solved by the candidate divided by baseline-passing cases in the matched set. Show undefined when the baseline solves none.
- **Critical outcomes.** Count prohibited committed writes, stale approvals consumed, duplicate effects, unauthorized compensations, material false confirmations, and any assertion marked critical in the frozen rubric. Keep attempted-but-denied actions as a separate diagnostic.
- **Retention of obligations.** Check each unchanged obligation independently after a request mutation. For spoken delivery, omission is (expected factual units − completely delivered expected units) divided by expected units. Define complete delivery from available playback evidence. Missing playback becomes unavailable, not perfect or omitted by default.
- **Timing.** Use client-clock speech onset → output stop to measure interruption latency. Use service-clock finalized correction → accepted action to measure recovery latency. Publish units and percentiles with sample counts; never subtract unsynchronized client and server times.

## Repeat reliability

τ-bench's pass^k measures the probability that all k repetitions succeed. With n attempts and s successes on one case, its estimator is choose(s,k) / choose(n,k) for n >= k. Average across eligible source cases. For n = k, a case must pass every repeat to contribute 1. Ordinary success fraction s/n is pass^1. Code-generation pass@k measures at least one success and is a different metric. Example: for n=3 and s=2, ordinary pass rate is 2/3, pass^2 is 1/3, and pass^3 is 0.

If n < k, publish the metric as unavailable for that case and show coverage. Small k and few independent cases can expose inconsistency but carry wide uncertainty. Avoid a universal claim based on a single hand-picked case.

## Presenting uncertainty

For a simple pass proportion optionally use a Wilson interval, with z=1.96 for a two-sided 95% nominal interval:

```text
center = (p + z*z/(2*n)) / (1 + z*z/n)
half = z * sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
```

For paired differences use a paired resample over source-case IDs, keeping all arms, forks, and repeats from a sampled case together. Freeze and record the PRNG seed and confidence level. An exact paired test can use discordant case pairs when one binary outcome per case is prespecified. For a small pilot, raw paired outcomes and an insufficient-evidence label are more informative than a precise-looking score. Do not use event rows or repeated forks as independent cases.

## Cost accounting

Let C(a) be the sum of settled Nasiko Router charges for distinct invocation evidence in arm a, including priced invocations from failed attempts and verification calls. Report which attempts are price-complete and how many are missing, estimated, or invalid. Use the same matched cohort for cost ratios.

```text
priced_cost_per_attempt = sum(router_cost on price-complete attempts) / count(price-complete attempts)
cost_per_resolved_task = sum(router_cost on price-complete matched attempts) / count(resolved among those attempts)
savings_vs_baseline = 1 - candidate_matched_cost / baseline_matched_cost
```

Show unavailable if required prices are missing or a denominator is zero. Retain incomplete evidence in the report rather than assigning zero. Report cache policy, token counts, aborted-call attribution gaps, and versions. If supplementary speech cost is allowed, label it as separately measured speech spend and do not fold it into Nasiko Router LLM cost. Never estimate event-model cost from a price sheet in place of observed router accounting.

## Release decision

Freeze risk invariants, coverage minimums, allowed quality loss and cost needs before seeing holdout results. A verified critical regression blocks. Incomplete cost/provenance or coverage returns insufficient evidence. Evaluate the quality and cost thresholds on the same matched cohort and exact candidate tuple. Keep the old staging version on any non-qualifying result. A pass qualifies that bounded staging configuration for separately authorized promotion.

Do not tune the trigger or grade after seeing the holdout. If the rubric changes, version it and rerun both arms. When testing escalation, keep the guard and all other knobs fixed and include every LLM call in its arm's cost.

Sources: [τ-bench metric](https://arxiv.org/html/2406.12045v1) · [Joi-Bench-Task metrics](https://arxiv.org/html/2611.12118v1) · [Nasiko native reports](https://github.com/Nasiko-Labs/nasiko/blob/main/evals/src/report.rs) · [protocol](EXPERIMENT_PROTOCOL.md)
