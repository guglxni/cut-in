# Review of merged replay and release work

The review baseline was `8a1d0acd39c7cc77f24adcc8b32202fa431b48f9`. All 25 PR heads from #29 through #53 are ancestors of that commit. Deekshith authored #29, #31–35, #37–44 and #49. This review covered the assembled control service, replay contracts and persistence, worker layouts and execution, tool fixtures and SDK transport, browser entry point, deployment workflow and release scripts.

| Priority | Location | Finding and change |
| --- | --- | --- |
| High | `services/tools/intent_scenario.py:25` | A fixture stage call could proceed after an unprepared intent. Hold writes before dispatch and record the preparation result. A static-authorization control verifies zero stage calls and an unchanged pointer. |
| High | `services/control/gate.py:50` | Missing safety fields and malformed policy or ledger inputs could count as valid or abort evaluation. Require typed evidence, validate the currency and compare unrounded ledger totals. Test the smallest charge above a threshold, competing promotions and pointer recovery. |
| High | `services/control/package.py:48` | Packaging reopened approved paths after scanning. Scan metadata and the same opened bytes used for hashing and publication. Refuse linked files, private grading paths and database sidecars. Exercise a file changed between validation and publication. |
| Medium | `services/tools/a2a_pair.py:26` | A reply with a foreign request ID or empty result could be treated as complete. Bind the RPC ID and response type, retain the direct-message context and refuse redirects. |
| Medium | `services/worker/grading.py:60`, `services/worker/qualify.py:83` | Unknown runner states could contribute to success. Hold unknown states, require stable pre-existing tests for preservation counts, flag conflicting visible inputs and allowlist public receipt fields. |
| Medium | `services/control/ops.py:41` | A failed restore could occupy the destination or validate different bytes from those restored. Stage a private copy, check integrity and publish exclusively. A retry succeeds after a failed backup or restore. |
| Medium | `services/control/yields.py:49` | Conflicting audit verdicts depended on input order. Track conflicting decisions per source and stage, require known authorship to credit independent gains and validate both method runs. |

## Issue disposition at the original review

| Issues | Evidence and outstanding acceptance |
| --- | --- |
| #1–6 | Merged bootstrap, contracts, lineage, booking fixture, intake and isolated grader. CI exercises a controlled container with networking disabled. |
| #7, #8, #17, #21 | Preflight, command capture and equivalent-input harness exist. The live workspace, attributable settled prices, consented Rust session and paired independent outcomes remain outstanding. |
| #9–11 | Shared variant contracts exist. End-to-end visible selection, failure classification and an interactive explorer need implementation and verification. |
| #12, #13, #23 | Controlled review and A2A fixtures run. The deployed protected-write decision, session-to-trace join and approved text case require live evidence. |
| #14, #24–26 | Paired and held-out reporting require a measured cohort, matched continuations and independently graded receipts. |
| #15 | Controlled hold and qualifying stage, unauthorized actor, replay, rollback, stale revision and contention covered. The report producer and live cohort are tracked by #14 and #24. |
| #16, #28 | Packaging has controlled verification. The measured shareable result and three-minute demonstration require a completed case and rights for its public evidence. |
| #18, #22 | Worker qualification and repeated sandbox tests are separate from admission to the Nasiko corpus. Real adapter evidence belongs to each issue. |
| #19, #20 | Session normalization and frozen-pool tooling exist. A consented Codex import and independently confirmed probe-eligibility gains remain outstanding. |
| #27 | The CI workflow queues ACR and deploys an immutable digest after checks. A configured environment, real HTTP smoke and independent cloud rollback receipts remain outstanding. |

Deekshith subsequently opened nine proposed Nasiko integration units (#54–62) and the strategy decision (#63). They cover native Python environment, parser and harvesting, the Nasiko Evals page, real server numbers, a model-switch gate and a guarded AgntID connector. The existing Cut In PRs do not deliver those upstream changes. [Proposal and dependency map](https://github.com/guglxni/cut-in/issues/63)

## Verification and scope

Run the locked Python API suite, the service-wide unittest suite, browser type checks, production build and shared wire-contract tests using the commands in the CI workflow. The SDK-specific tests exercise the pinned AgntID client separately. The staging gate accepts an internal report supplied by a trusted producer. Live use requires the independently bound report described in #14. Synthetic thresholds, model names and prices in the gate tests demonstrate the decision rule only.

[CI workflow](../.github/workflows/ci.yml) · [Release tests](../services/control/test_gate.py) · [Evidence package tests](../services/control/test_package.py) · [Issue tracker](https://github.com/guglxni/cut-in/issues)

## Follow-up review of Deekshith’s contributions

The original 15 contribution PRs listed above were verified as ancestors of the application branch. Later upstream-shaped changes use the separate `nasiko/base` branch in this repository. The application and native Nasiko source trees have independent histories.

| Work | Verified implementation and remaining evidence |
| --- | --- |
| #9–11, #22 | The worker explores bounded subsets from immutable inputs and classifies held or failed runs. The web explorer exposes the frozen probe matrix. A real formatting fix produced one fail-to-pass and 38 pass-to-pass checks on the worker. Its layout differs from the native locked Python shape. [Qualification](https://github.com/guglxni/cut-in/pull/65) · [Selector](https://github.com/guglxni/cut-in/pull/66) · [Explorer](https://github.com/guglxni/cut-in/pull/76) |
| #54–56 | Native Python detection reads a pinned Git tree, rejects nested projects and protects the test runner. Native pytest evidence and the public SWE-bench projection have distinct semantics. The grading path admits only comparable results. The synthetic CLI transition from a candidate to a frozen, verified dataset exercises an explicit screening decision. [Integration](https://github.com/guglxni/cut-in/pull/74) · [Layout](https://github.com/guglxni/cut-in/pull/78) · [Screening fixture](https://github.com/guglxni/cut-in/pull/81) · [Parser](https://github.com/guglxni/cut-in/pull/82) |
| #58–60 | The native gate checks paired first attempts and settled prices. Model identity, duplicates, infrastructure failure, incomplete runs and missing charges can hold a decision. The page presents the same decision as the CLI, with each model’s paired rate, range, cost per task and share of reference cost. The priced live cohort is tracked by #57 and #59. [Gate](https://github.com/guglxni/cut-in/pull/75) · [Decision](https://github.com/guglxni/cut-in/pull/80) · [Mock walkthrough](evidence/native-ui/README.md) |
| #12, #61–62 | The AgntID gateway checks connector namespace, active task ownership and prepared intent. Promoting a policy requires the matching recorded gate, run, model pair and immutable target. Tests cover cross-task calls, retries and rollback. A real runtime decision, Nasiko operator approval and jointly attributed trace remain outstanding. [Gateway](https://github.com/guglxni/cut-in/pull/77) · [Promotion](https://github.com/guglxni/cut-in/pull/79) |
| #27 | The release workflow submits a commit-scoped context to Azure ACR, verifies the deployed digest and can smoke-test the verified revision through ingress. A dedicated configured staging target and real image/policy rollback receipts are outstanding. [Cloud verification](https://github.com/guglxni/cut-in/pull/83) |
| #63, #71 | One upstream PR proposes Python replay, the model-switch gate and the AgntID MCP example on Nasiko’s main branch. The maintainer scope discussion is open. [Upstream PR](https://github.com/Nasiko-Labs/nasiko/pull/388) · [Scope issue](https://github.com/Nasiko-Labs/nasiko/issues/386). [Publication handoff](https://github.com/guglxni/cut-in/issues/71) |

No measured model ranking, savings or live guarded promotion follows from these fixtures. The live experiments from the original review retain their own acceptance criteria.
