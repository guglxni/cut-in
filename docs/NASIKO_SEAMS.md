# Nasiko source seams (CI-17)

Read from [Nasiko-Labs/nasiko](https://github.com/Nasiko-Labs/nasiko/tree/f9ad869d9940d1dd9fbf225612186bcc5df066e9)
at `f9ad869`. This is source reading. Nothing here was built or run.

| Seam | Where | What it means for Cut In |
| --- | --- | --- |
| Language support | `evals/src/spec.rs:42` (`Language` has only `Rust`), `:53-54` (`propose` returns `None` without `Cargo.toml`), `:82` (`LogParserKind::Cargo`) | The native baseline needs a **Rust** repository. Pytest needs a new language, spec proposal and log parser (CI-18). |
| Batch inputs | `runtime/src/batch.rs:56-63` (`BatchJob.inputs`), `server/src/evals/attempt.rs:146` | An initial patch can be one more input file, applied by the agent script before `opencode run`. With no file, behavior is unchanged. |
| Raw patch capture | `evals/src/agent.rs:9` (`SAVE_DIFF`), `:29` (`script`), `attempt.rs:170` (`before_stop`) | The diff is `git diff --cached --binary` against the image's **root** commit and is taken even after a time limit. A patch applied after that commit is therefore part of the successor's output, which is the net patch from the base that grading requires. Do not commit the initial patch into the root. |
| Graded patch | `attempt.rs:245-252` (`graded_patch`, `diff::without_tests`) | Candidate test edits are dropped before grading. `services/worker/workspace.py` follows the same rule and additionally rejects harness edits. |
| Empty patch | `attempt.rs:203` | Grading is skipped and the attempt cannot resolve. |
| Network | `runtime/src/batch.rs:31` (`BatchNetwork`), `attempt.rs:161` | Agents get `RouterOnly`; graders get no network. |
| Model attribution | `attempt.rs:230` (`model_name` from the run's config) | The attempt record names the **requested** config. The observed model must be read from Router usage rows before a claim. |
| Pricing | `attempt.rs:39-56` (priced preflight), `:298-328` (`finalize`), `evals/src/report.rs:23` (`cost_usd: Option<f64>`) | Unpriced stays `None`. Costs are floating point; convert from the ledger to decimal strings before `services/control/gate.py`. |

Implications for the handoff extension (owned by CI-25, recorded here because the baseline review found them):
verify patch capture in the bounded stop mode, and verify that a failed initial `git apply` stops the
attempt instead of silently running from the clean base.
