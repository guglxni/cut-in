# Research methods adopted by Cut In

| Source | Design translation | Evidence to verify |
| --- | --- | --- |
| [SWE-bench](https://arxiv.org/abs/2310.06770) | Derive tasks from actual code history and use independently applied regression and preservation tests. | Base failure, fixed pass, isolated patch-grade and clear task prompts. Public-source familiarity remains a limitation. |
| [Delta debugging](https://www.st.cs.uni-saarland.de/papers/tse2002/tse2002.pdf) | Compare controlled code-change subsets under the same environment. | Stable probe vectors and explicit invalid or interacting groups. |
| [Handoff Debt](https://arxiv.org/abs/2606.02875) | Measure the effort of taking over a repair. Our controlled variable is the inherited code. | Matched successors, priced stages and run bounds. |
| [Nasiko Replay Evals](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/docs/EVALS.md) | Reuse native harvest, screening, repeated gating, OpenCode, and Router prices. Extend the language detection boundary. | Repeatable pytest support and native baseline run. |
| [AgentRx](https://arxiv.org/abs/2602.02475) | Attach stable failure codes and trace references to the first observed failing stage. Use review for uncertain diagnoses. | Independent review of labels and trace references. Failure categories do not by themselves establish root cause. |
| [τ-bench](https://arxiv.org/abs/2406.12045) | Measure repeated success and grade an optional deployed text agent against durable state, then preserve false/unsafe behavior in the event record. | Source-clustered all-k reliability and independent outcomes. |
| [FrugalGPT](https://arxiv.org/abs/2305.05176) and [RouteLLM](https://arxiv.org/abs/2406.18665) | Measure compute–quality trade-offs across fixed reference, fixed candidate and a simple predeclared rule. | Matched costs, routing-time inputs only, independent holdout and explicit insufficient coverage. |
| [Wilson's score interval](https://doi.org/10.1080/01621459.1927.10502953) | Show uncertainty for a simple proportion and use paired analysis for model differences. | Interval assumptions, raw sample sizes, pairing and missingness analysis. |

The [patch handoff specification](PATCH_HANDOFF.md) reviews delta debugging, repair overfitting, recent trajectory routing, work transfer and patch pruning. Its controlled variable is which tested code changes the same stronger successor inherits.

Core engineering tests whether pytest qualification survives real source variation and whether a reviewer can explain a paid paired disagreement. Treat apparent task-family wins as exploratory until a held-out evaluation supports them. A blocked gate may reflect verified quality loss or insufficient evidence. Show which applies.

[Math and gate policy](EVAL_MATH.md) · [Experiment protocol](EXPERIMENT_PROTOCOL.md)
