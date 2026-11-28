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

## Issue disposition at review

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
