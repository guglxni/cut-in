# Test patch subsets before handing work to a stronger model

## Product question

Can a team pay for a cheaper coding model to make useful progress, keep the parts that survive targeted checks, and spend premium tokens only on the work that remains? Cut In measures whether a stronger model does better with the **tested subset** of a predecessor's changes, its full draft, or the original code.

A conventional model comparison makes a decision per model. The proposed experiment makes an intervention inside one real repository task and shows its evidence at the level of change groups. The browser calls the action **Test this subset**. It can show a public behavior restored by dropping a group, what code the successor inherited, and the independent result and charged price of each continuation. The showcase remains valid if restarting wins. That result indicates where carrying the cheap draft hurt.

## What the research contributes

| Work | Applied to this design |
| --- | --- |
| [Zeller and Hildebrandt, Simplifying and Isolating Failure-Inducing Input](https://www.st.cs.uni-saarland.de/papers/tse2002/tse2002.pdf) | Test controlled subsets of changes against reproducible behavior. For a small group count enumerate all subsets instead of using the paper's general minimization algorithm. |
| [Is the Cure Worse Than the Disease?](https://www.cs.cmu.edu/~clegoues/docs/smith15fse.pdf) and [Are “Solved Issues” in SWE-bench Really Solved Correctly?](https://arxiv.org/abs/2503.15223) | Tests used to construct or select a patch give limited evidence about unseen behavior. Use a separate, frozen hidden grade. Report both outcomes. |
| [Handoff Debt](https://arxiv.org/abs/2606.02875) and [SWE-Shift](https://arxiv.org/abs/2610.32196) | Study successor behavior from controlled workspace conditions. Hold the successor harness, task and budget fixed. Measure the work and cost of picking up partial changes. |
| [SWE-Router](https://arxiv.org/abs/2607.00053) and [CodeRescue](https://arxiv.org/abs/2607.19338) | Prior work already uses execution evidence to decide whether to continue, retry or escalate. This experiment varies which changes the same stronger successor receives and exposes the test evidence for the selection in Nasiko. |
| [REFINE](https://arxiv.org/abs/2510.03588) and [RECAP](https://arxiv.org/abs/2608.13292) | Partial-fix aggregation and post-generation pruning already exist. Cut In evaluates deterministic, visible-test-guided selection from one cheap draft, charges the complete policy, and measures its effect on a separate successor under matched conditions. |

These papers motivate the method. None establishes that selective handoff improves Cut In's real corpus. Treat each paper's result in its own domain and treat public-history familiarity as a limitation. [Requirements R-21 and R-22](../REQUIREMENTS.md) define distinct acceptance for the selector and the successor experiment.

## One real work item, six stages

1. Admit a genuine pytest-backed fix using the existing Nasiko qualification path. Build a clean pre-fix snapshot. Before candidate runs, freeze visible probes sourced from the issue description and pre-existing tests. A **reproduction probe** initially fails for the reported behavior. A **preservation probe** initially passes for a behavior the change must keep. The hidden overlay stays with the independent grader and contains tests or variants absent from the visible probes. Require a reviewed source for each probe and record overlap risk.
2. Run a bounded cheap OpenCode attempt from the base. Capture its patch after the batch finishes. The patch is the checkpoint. Include the actual model identity, scope, base/image and probe digests, run ID and charged trace IDs. A second model starts a fresh process from a reconstructed checkout. It receives the original prompt and visible test commands.
3. Split the patch into dependency-aware change groups. Begin with at most three groups and use whole files or verified independently applicable hunks. Reject unsupported binaries, test, build and dependency edits, path escapes and changes that cannot be reconstructed cleanly. Cap patch size and evaluation time. Keep test inputs, dependencies and execution commands outside candidate modification.
4. Materialize each subset against the same base in an isolated checkout. Run the frozen visible probes without network. Keep outcome vectors for all subsets, including full patch and empty base. Distinguish a measured failing test from invalid application, collection error, resource timeout, and flaky or missing evidence.
5. Pick the subset with the most restored reproduction probes among subsets preserving every required passing probe. A nonempty subset must improve at least one reproduction over the base. Break ties by fewer changed lines, then stable group IDs. Handle the empty subset, a tie, no eligible subset, an incomplete search and identical full/selected states explicitly. A change group can help in combination and fail alone.

For a valid subset S let P(S) indicate that all required preservation probes passed. Let R(S) count reproduction probes that failed at baseline and now pass. The selector searches the finite set of tested subsets with P(S) true and R(S) greater than zero. It maximizes R(S), then minimizes changed lines, then uses a stable group ordering. Up to three groups yield at most eight subsets including base and full draft. This establishes a preference among those variants and probes. Hidden quality is estimated only by the independent continuations and grading.
6. Execute the continuations with separate credentials and state. Apply each output to a clean base in a fresh network-disabled grader using the previously frozen hidden overlay. Persist terminal grade, checked subset, run model identity, measured costs and evidence links. Provide the original issue and identical neutral prompt template to every premium branch. If a later product version supplies a special handoff note, measure that separately.

```mermaid
flowchart LR
    A[Real pre-fix code and issue] --> B[Bounded cheap OpenCode draft]
    B --> C[Test subsets with visible pytest probes]
    B --> D[Premium keeps full draft]
    C --> E[Premium keeps tested subset]
    A --> F[Premium restarts from clean code]
    D --> G[Independent hidden grading]
    E --> G
    F --> G
    G --> H[Compare grade, cost and time]
```

### What the judge can operate

The browser opens one real checkpoint with change groups and a probe matrix. The judge toggles an observed group and sees its exact variant hash, public probe status and evidence link. If ready-to-run, execute one short visible probe in the approved sandbox. A sample with a failed preservation test that passes after removal shows the mechanism clearly. Compare the three actual continuations and their hidden outcomes. Use replay from recorded artifacts for long runs. Show a live label only for an actual new run. An illustrative teaching case stays separate.

## Experiment and metric contract

Keep two questions distinct. The **handoff experiment** asks what the premium model can do under matched post-checkpoint limits. The **operational evaluation** asks whether a deployable routing policy beats premium from the start on the complete cohort.

| Arm | Starting state | Accounting |
| --- | --- | --- |
| Cheap finish | Full cheap draft, same fresh continuation interface | Cheap prefix + cheap finish |
| Premium full handoff | Full cheap draft | Cheap prefix + premium finish |
| Premium selective handoff | Deterministic accepted subset | Cheap prefix + premium finish, plus separate probe compute/time |
| Premium restart after checkpoint | Unchanged base | Sunk cheap prefix + fresh premium finish, at the same post-cut limit |
| Premium from start | Unchanged base, start-to-finish budget set before evaluation | Premium end-to-end charges only |

The strongest first controlled comparison is **premium selective vs premium full vs premium restart**. All three premium continuations use the same remaining budget. The always-premium baseline can use the common total wall-clock or action budget at the declared cut. Report exact enforcement and actual consumed time or tokens. The cheap finish is useful for estimating the premium intervention gain. A native uninterrupted cheap baseline can be measured separately if a fresh session materially changes cheap behavior.

For source case i compare grade and total charge with paired differences. Show the raw wins and losses for each comparison. Report the share of frozen tasks with valid visible probes, valid cheap drafts and an actionable subset, and the sign of the change in hidden grades when work was retained. Label a one-case trace as a mechanism demonstration. For a broader pilot, prespecify a source-eligible cohort, set a few development cases aside and aim to qualify 12–20 held-out cases if time allows. Publish actual sample size and no recommendation when uncertainty, coverage or prerequisites fall short. [Evaluation math](EVAL_MATH.md)

Compare the deployment policy on **all** held-out tasks, including cases where the draft was empty, the action was inapplicable, or the full draft and selected subset coincide. Freeze a conservative fallback such as a premium restart on inconclusive public evidence. Count the sunk cheap prefix before that restart. One policy can avoid a second call when a predeclared cheap-final rule accepts the draft. Choose selection and fallback rules on development cases and freeze before holdout. Do not choose whichever continuation happened to pass the hidden tests.

Charge shared prefix usage once per hypothetical deployed policy. The experiment's actual bill includes the prefix once plus all distinct priced calls. Include retries, aborted charged calls and post-turn verification if present. Report CPU time, sandbox runs, and wall time separately from Router dollars. Do not scale cost by tokens or infer missing charges. Duplicate or unattributed price evidence makes the relevant comparison unavailable.

For tiny samples, report paired counts and coverage with conservative uncertainty. Report cost-vs-quality points for policies that could actually be deployed. If the policy offers good economics and sufficient predeclared quality and coverage, subject its exact manifest to the existing staging gate. Record when a valid tested subset still loses the hidden grade, when full state harms recovery, and when the visible probes give inconclusive evidence. Conditional effects on the tested changes do not prove universal correctness.

## Implementation scope

| Seam | Plan |
| --- | --- |
| Nasiko baseline | Use the native supported source through dataset, paid attempts and no-network grading. Finish the Python adapter and one real priced pair before adding continuation runs. |
| Capture | Use the pinned OpenCode harness's terminal `raw.patch` and attempt metadata. [Capture script](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/evals/src/agent.rs) · [Router adapter](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/evals/src/opencode.rs) Verify capture for the bounded stop mode. Use the persisted base snapshot for reconstruction. Keep raw session exports private. |
| Resume | Add or wire a reviewed optional initial patch to the batch input manifest. Apply it to a pristine workspace before invoking a new OpenCode process. Default to current native behavior when absent. Pass only a model config ID and scoped Router auth. Both provider and model are verified from actual usage. |
| Probe evaluation | Run a deterministic bounded subset worker on the same approved Nasiko batch environment. No Python code generated by the agent runs on the Azure web container. Cache by full frozen input digest. Every recorded variant uses its own workdir. |
| Evidence adapter | Record checkpoint digest, variant group IDs, probe vectors, attempt IDs, hidden outcomes, cost linkage, stage versions and coverage. Bind report and release gate to the handoff and fallback rule digest. |
| Presentation | Add a subset view and a three-branch comparison to the existing Cut In report. The gate consumes frozen reports. No credentials, hidden tests or private source output enter browser artifacts. |

Core controls use at most three groups and eight visible test variants, one cheap draft and the three matched premium continuations on one real eligible case. CI-09 owns deterministic grouping and the subset worker. CI-25 owns the initial-patch contract, three paid continuations and pilot. Start paid handoff checks after the native two-price smoke and the subset worker pass. Add the cheap continuation, always-premium comparator and more tasks for a policy recommendation. Larger automated diff grouping, online routing, multi-agent coordination and learned classifiers remain separate experiments.

The final patch is always measured from the canonical base, including inherited changes. Acceptance for the showcase is a reproducible selected subset and matched successor results on a real, qualified case. Require observed real Router charges for the claims. A measured null result or unsafe handoff is useful. If no case yields a meaningful subset, report coverage and retain the ordinary paired replay as supporting submission evidence.

[Python replay](CODING_EVALS.md) · [Verified upstream code](INTEGRATIONS.md) · [Demo](DEMO.md) · [Delivery plan](../PLAN.md)
