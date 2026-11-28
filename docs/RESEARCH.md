# Research foundations and design translations

The [full literature scan](https://agent.tinyfish.ai/research/01a220bf-abbb-7f16-8860-1c48174b86b8) covered voice interruption, agent recovery, routing, benchmarks and diagnostics. Primary sources below support the design. Published numbers are authors' results, and no Cut In measurement is implied. When implementing, follow the cited primary definition of pass^k and the Speech Engine interruption API rather than an illustrative metric or TTS snippet in the scan.

| Research | Method to integrate | Boundary |
| --- | --- | --- |
| [The Replay Gap](https://arxiv.org/abs/2608.08239) | Branch from reproducible tool/world state and execute new post-fork actions. Run same-model controls to estimate stochastic divergence | Authors report 61–94% post-fork action changes on their study; measure separately in Cut In |
| [Joi-Bench-Task](https://arxiv.org/html/2611.12118v1) | Controlled intervention anchored to a tool phase or delivered speech; preserve unaffected obligations; measure resumption and omissions | Authors' audio scheduler and omission judge are reference methodology, not a required dependency |
| [InterruptBench paper](https://arxiv.org/abs/2604.00892) and [code](https://github.com/HenryPengZou/InterruptBench) | Typed addition, revision, retraction and no-change cases | Published environment is web navigation; treat its synthetic extensions as derived |
| [Model Interruption Bench](https://aclanthology.org/2026.emnlp-main.2349/) | Separate timing from semantic correctness and distinguish backchannels | Its task evaluates an agent interrupting a speaker with math corrections; Cut In focuses on user interruption |
| [τ-bench](https://arxiv.org/html/2406.12045v1), [τ²-Bench](https://arxiv.org/abs/2506.07982) | Grade terminal state with task policy; track all-k reliability; state changes may come from user and agent | A terminal snapshot alone cannot prove a valid ordered history |
| [τ-Voice](https://arxiv.org/html/2603.13686), [τ-Multilingual](https://arxiv.org/abs/2609.35820), [repo](https://github.com/sierra-research/tau2-bench) | Separate acoustic/turn-taking measurements from task completion. Try a consented English/Hinglish meaning-preserving pair after the core | Preserve benchmark and language-pack versions. Public tasks do not count as the team's independent real sessions |
| [SecondChance](https://arxiv.org/abs/2611.31586) | Score error repair, completed task and state preservation independently | Checkpoint-assisted recovery and full workflow quality use separate denominators |
| [Safe to Resume?](https://arxiv.org/abs/2608.29381) and [Sagas](https://www.cs.cornell.edu/andru/cs711/2002fa/reading/sagas.pdf) | Snapshot coherent external and internal state. A past commit remains in history and changes through a subsequent scoped compensation | Some actions are irreversible. Grade unresolved effects and recovery honestly |
| [AgentRx paper](https://arxiv.org/html/2602.02475) and [code](https://github.com/microsoft/AgentRx) | Attach stable failing assertion IDs and evidence to the first observed violation in a normalized timeline | This localizes observations. Causal conclusions need a controlled follow-up |
| [Metamorphic testing](https://www.cse.ust.hk/~scc/publ/CS98-01-metamorphictesting.pdf) | Alter a single condition and state expected differences plus invariants before running | Derivative forks are not independent historical tasks |
| [SABER](https://arxiv.org/html/2512.07850) | Spend verification effort on mutations and revised constraints | Keep commit policy constant across experimental arms |
| [FrugalGPT](https://arxiv.org/abs/2305.05176), [RouteLLM](https://arxiv.org/abs/2406.18665) | Compare cheap, premium and trigger-based escalation, counting all calls | A stage-triggered fixed rule is a pilot. Train candidate routing only with enough separate dev data |
| [SWE-bench](https://arxiv.org/abs/2310.06770) and [Nasiko evals](https://github.com/Nasiko-Labs/nasiko/blob/main/docs/EVALS.md) | Task from actual issue and commit, independent hidden regression checks, stable environment and held-out tests | Do not claim cross-language/harness extension until a real matched run passes qualification |

## Specific hypotheses

1. A timing intervention around a consequential commit can change the correct ordered trajectory, even if both paths converge on the same final record.
2. Evaluating speech, proposal, authorization and commit separately reveals failures that one terminal score hides.
3. A narrowly triggered stronger model might improve recovery cost/quality relative to always-cheap. Compare it with always-premium and disclose uncertainty. Keep the same actual safety preconditions in all arms.
4. A checkpoint-backed trace inspection can help identify whether a real linked code regression or a model change improves outcomes. The conditional relation is a target for measurement.

## Research backlog

- **Core.** Executed branches, calibrated hidden checks, measured costs and a functional gate.
- **Diagnostic.** Distinct event and playback evidence, controlled one-variable reruns, documented provenance and measured source yield.
- **Later.** Expanded full-duplex benchmark integration, paired multi-run reliability and audio artifact alignment, more domains and offline export for head-to-head replications.

Read [math](EVAL_MATH.md) before adopting paper terms. Pair qualification with observed run results. [Experiment protocol](EXPERIMENT_PROTOCOL.md)
