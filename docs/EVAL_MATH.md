# Evaluation mathematics and decision rules

## Variant selection

For each valid variant S, let P(S) be 1 when every required visible preservation probe passes and 0 when a required preservation probe fails. Keep missing, invalid and flaky statuses outside this binary score. Let R(S) count the visible reproduction probes that failed on the clean base and pass on S. Eligible subsets have complete evidence, P(S)=1 and R(S)>0. Select the variant maximizing R(S), then minimizing changed line count under the frozen representation, then comparing canonical ordered group IDs. Freeze search completeness and tie-handling before runs. The draft holds at most three change groups in the first implementation. A proper nonempty subset excludes the empty and full variants.

The selection estimates visible reproduction and preservation behavior for the specific variants. Independently grade each premium output against the untouched base and frozen private overlay.

## Pairing and uncertainty

A source task is the analysis unit. Repeats, variant trials and near-duplicate imports sharing a source stay together. For each arm a and case i, Y(i,a) is 1 when all mandatory hidden checks pass, and 0 for an observed behavioral failure. Invalid or unavailable grades have no Y. Report valid/scheduled, resolved/valid, resolved/scheduled, eligible-triple coverage and priced-complete coverage.

For a binary comparison let n11 mean both pass, n10 reference only, n01 candidate only and n00 neither. Let n be their sum. Reference rate is (n11+n10)/n, candidate rate is (n11+n01)/n, paired difference is (n01−n10)/n, and baseline match is n11/(n11+n10). Show exact counts for selective vs full, selective vs restart and operational policy vs premium from the start. A zero denominator yields unavailable.

For the triple condition report joint coverage and show full vs selected vs clean outcomes per source. Retain raw pair counts and paired differences. For a simple independent proportion use a Wilson interval if helpful. For paired uncertainty, resample source clusters retaining all arms and repetitions and record seed, confidence and sample counts. Tiny samples or few discordances require the raw table and an appropriately limited claim. If D is the sum of observed signed paired outcomes and m of N scheduled cases lack a pair, a conservative full-schedule range is [(D−m)/N, (D+m)/N].

For repeated trials, estimated all-k reliability is choose(s,k)/choose(r,k) for r observed trials and s successes with r≥k. Report valid trial counts and missingness separately. [τ-bench reliability measure](https://arxiv.org/abs/2406.12045)

## Native model switch

The native gate uses first attempts on the same tasks. With `n` complete pairs, let `w` count tasks solved by the candidate alone and `l` tasks solved by the reference alone. The resolved-rate difference is `(w − l) / n`. The gate inverts one-sided binomial Chernoff bounds for each event rate and divides the 5% error budget across four tails. Subtracting the upper bound for losses from the lower bound for wins gives the lower endpoint for the difference. Reversing the endpoints gives the upper bound. The gate names the method `paired_chernoff_bonferroni_v1` in its JSON. [Native implementation](https://github.com/guglxni/cut-in/blob/nasiko/base/evals/src/switch.rs) · [Nasiko contribution](https://github.com/Nasiko-Labs/nasiko/pull/388)

With ten identical pairs, the upper bound for each unobserved event is `1 − (0.05 / 4)^(1/10)`, about 35.5%. With 100 identical pairs it falls to about 4.3%. These are worked examples. The bounds assume independent tasks sampled from the target workload. Many tasks from a single session can overstate how much independent evidence a run provides.

## Costs and operations

Let B(i) be the exact settled charge for the shared cheap draft. Let T(i,a) be the total unique settled charge for one continuation. For an evaluated after-draft path the per-case policy cost is B(i)+T(i,a). A clean restart after the checkpoint pays the sunk draft. Always-premium pays only its own end-to-end calls. Actual experiment spend includes B(i) once plus all distinct measured continuations and billed retries. Repeated prefixes have their own evidence IDs. Report preparation/reviewer and probe CPU/wall-clock costs separately. Use exact decimal money and known currency. Unsettled, duplicate or unbound rows cannot become zero.

Absolute cost per task uses the declared cohort, including all attributed paid calls required by that policy. Cost per resolved divides total complete policy costs by resolved cases. Relative savings are 1−candidate/reference on the same accounting cohort with positive known reference costs. Conditional eligible-triple savings are scoped to that subset and cannot represent ineligible work. Report the share of drafts actionable, invalid and not applicable. [Router attribution](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/docs/TOKEN_ATTRIBUTION.md)

Freeze acceptable quality loss, minimum coverage, budget and critical failures before evaluating held-out policy. Compare exact config and report digests. A missing required price, wrong model, nonqualifying quality or critical regression holds the active pointer. A valid recommendation can be staged with authorization and compare-and-set. [Protocol](EXPERIMENT_PROTOCOL.md) · [Research](RESEARCH.md)
