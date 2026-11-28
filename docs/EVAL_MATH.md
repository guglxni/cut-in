# Evaluation mathematics and decision rules

## Denominators

A source work item is the analysis unit. Repeats, multiple attempts, duplicate imports and derived variants of the same fix stay in the same cluster. Freeze the cohort before comparing models. Report source type, the count scanned and admitted, and which stage rejected each input. Count session-linked and history-only intake separately.

For arm a and case i, Y(i,a) is 1 when the mandatory independently graded tests all pass, and 0 when they yield a measured unresolved result. An invalid or unavailable grade has no Y. Report resolved / valid grades, valid / scheduled, resolved / scheduled as a conservative operational rate, and cost coverage. When relying on complete pairs, display who dropped out and include a worst-case missingness bound.

## Pairing and uncertainty

For complete pairs let n11 denote both models passing, n10 reference only, n01 candidate only, and n00 neither. Let n be their sum.

```text
reference_rate = (n11 + n10) / n
candidate_rate = (n11 + n01) / n
paired_delta = (n01 - n10) / n
baseline_match = n11 / (n11 + n10)
```

A rate with a zero denominator is undefined. Publish all four counts. For simple independent proportions use a Wilson interval with the declared confidence level. For paired differences resample source clusters while retaining arms and all repeats together, and record the seed and number of resamples. A percentile bootstrap may be misleading on tiny samples or no observed disagreement. At small n publish raw discordance and retain an insufficient-evidence verdict as required by the frozen policy. An exact paired test on prespecified binary outcomes can use discordance with the binomial null. A nonsignificant result alone does not establish noninferiority.

For one planned binary result per arm and N scheduled source clusters, signed deltas for missing pairs are bounded by -1 and +1. If D is the sum of observed pair deltas and m=N-n, a conservative schedule-level range is [(D-m)/N, (D+m)/N]. Tighten the range only when a known arm grade supplies a valid bound on the missing arm. Report slices as exploratory unless declared before the held-out run.

For repeated planned trials, the estimated chance that all k distinct sampled trials pass is choose(s,k)/choose(r,k) for r observed grades and s passes, r ≥ k. Show the contributing case count and report invalid runs separately. At least one success uses a different calculation. [τ-bench reliability](https://arxiv.org/abs/2406.12045)

## Cost

For each arm sum exact settled Nasiko Router charges using unique priced evidence IDs and verified trace-to-attempt linkage. Record the currency and price scope. Include failed, retried and aborted billed calls when attributable. Record preflight, corpus rewrite/reviewer and staging decision overhead separately from the per-attempt cost denominator. Show unmatched charges and their status. Never infer a zero from an absent row.

```text
cost_per_attempt = settled_attempt_cost / count(price_complete_attempts)
cost_per_resolved_task = settled_cost_on_matched_cohort / count(resolved_on_cohort)
savings_at_matched_usage = 1 - candidate_cohort_cost / reference_cohort_cost
```

A model comparison uses the same price-complete matched case set and repeated-run policy. Display counts and missingness. The savings comparison is unavailable with a zero reference cost, unknown currency or incomplete required matched pricing. Cost for an arm with no resolved tasks remains disclosed. [Router attribution](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/docs/TOKEN_ATTRIBUTION.md)

## Patch handoff comparisons

On eligible checkpoints compute paired grade and price differences for selected subset vs full draft and selected subset vs clean restart. Hold the successor configuration and remaining budget fixed. Report pair coverage, eligibility and the all-cohort comparison of a frozen policy against premium from the start. A suffix comparison charges the shared cheap draft once per hypothetical policy and omits it from a difference only when both arms used the same prefix. The experiment ledger counts that actual prefix once across siblings. Report probe compute and elapsed time separately. [Protocol and ledger semantics](PATCH_HANDOFF.md)

## Gate

Freeze required sample and coverage, maximum tolerable quality loss d, critical assertions and cost requirement. Bind every verdict to the exact pair, corpus, runner, budget and evidence digest. An observed critical regression blocks. Insufficient provenance, grade, pricing, model identity or cohort coverage yields an insufficient-evidence verdict. Passing requires the prespecified lower quality bound to exceed or meet -d and the prespecified cost requirement. Approvals and release pointer updates use an authorized atomic compare-and-set. Any threshold changes create a new policy revision.

[Experiment protocol](EXPERIMENT_PROTOCOL.md) · [Research](RESEARCH.md)
