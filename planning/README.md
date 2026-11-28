# GitHub Unit index

[Live issues](https://github.com/guglxni/cut-in/issues) · [Delivery plan](../PLAN.md) · [AI-DLC](../docs/AIDLC.md)

Issue numbers and owners are stable across the Nasiko replay pivot. Fetch native status and blockers before starting work. P0 denotes the submission path. P1 and P2 extend reach and robustness.

| Unit | Milestone | Priority | Issue | Blocked by |
| --- | --- | --- | --- | --- |
| CI-01 | M1 | P0 | [#1 Bootstrap offline checks and Azure CLI deployment](https://github.com/guglxni/cut-in/issues/1) | – |
| CI-02 | M1 | P0 | [#2 Define versioned replay and evidence contracts](https://github.com/guglxni/cut-in/issues/2) | [CI-01](https://github.com/guglxni/cut-in/issues/1) |
| CI-03 | M1 | P0 | [#3 Persist replay evidence and staging revision state](https://github.com/guglxni/cut-in/issues/3) | [CI-02](https://github.com/guglxni/cut-in/issues/2) |
| CI-04 | M1 | P2 | [#4 Implement isolated tool state for optional text A2A](https://github.com/guglxni/cut-in/issues/4) | [CI-03](https://github.com/guglxni/cut-in/issues/3) |
| CI-05 | M1 | P0 | [#5 Admit public fix history with provenance and exclusions](https://github.com/guglxni/cut-in/issues/5) | [CI-02](https://github.com/guglxni/cut-in/issues/2) |
| CI-06 | M1 | P0 | [#6 Prove independent hidden grading and failure handling](https://github.com/guglxni/cut-in/issues/6) | [CI-02](https://github.com/guglxni/cut-in/issues/2), [CI-05](https://github.com/guglxni/cut-in/issues/5) |
| CI-07 | M2 | P0 | [#7 Verify Nasiko workspace and two priced Router configs](https://github.com/guglxni/cut-in/issues/7) | [CI-01](https://github.com/guglxni/cut-in/issues/1) |
| CI-08 | M2 | P0 | [#8 Run a real paired Python replay through Nasiko](https://github.com/guglxni/cut-in/issues/8) | [CI-03](https://github.com/guglxni/cut-in/issues/3), [CI-06](https://github.com/guglxni/cut-in/issues/6), [CI-07](https://github.com/guglxni/cut-in/issues/7), [CI-18](https://github.com/guglxni/cut-in/issues/18) |
| CI-09 | M2 | P1 | [#9 Add a reproducible corpus import and review command](https://github.com/guglxni/cut-in/issues/9) | [CI-05](https://github.com/guglxni/cut-in/issues/5), [CI-17](https://github.com/guglxni/cut-in/issues/17) |
| CI-10 | M2 | P0 | [#10 Classify failed attempts with redacted source evidence](https://github.com/guglxni/cut-in/issues/10) | [CI-08](https://github.com/guglxni/cut-in/issues/8) |
| CI-11 | M3 | P0 | [#11 Build the interactive evidence and model loss dashboard](https://github.com/guglxni/cut-in/issues/11) | [CI-14](https://github.com/guglxni/cut-in/issues/14) |
| CI-12 | M3 | P2 | [#12 Apply Nasiko authorization to optional text A2A tools](https://github.com/guglxni/cut-in/issues/12) | [CI-04](https://github.com/guglxni/cut-in/issues/4), [CI-07](https://github.com/guglxni/cut-in/issues/7) |
| CI-13 | M3 | P2 | [#13 Replay a deployed text A2A case with independent outcome checks](https://github.com/guglxni/cut-in/issues/13) | [CI-06](https://github.com/guglxni/cut-in/issues/6), [CI-12](https://github.com/guglxni/cut-in/issues/12) |
| CI-14 | M3 | P0 | [#14 Publish an auditable paired quality and cost report](https://github.com/guglxni/cut-in/issues/14) | [CI-08](https://github.com/guglxni/cut-in/issues/8), [CI-10](https://github.com/guglxni/cut-in/issues/10) |
| CI-15 | M3 | P0 | [#15 Implement an evidence-bound staging model switch gate](https://github.com/guglxni/cut-in/issues/15) | [CI-03](https://github.com/guglxni/cut-in/issues/3), [CI-14](https://github.com/guglxni/cut-in/issues/14) |
| CI-16 | M3 | P0 | [#16 Deliver the real Python replay report and three-minute demo](https://github.com/guglxni/cut-in/issues/16) | [CI-11](https://github.com/guglxni/cut-in/issues/11), [CI-15](https://github.com/guglxni/cut-in/issues/15), [CI-25](https://github.com/guglxni/cut-in/issues/25) |
| CI-17 | M2 | P0 | [#17 Run the native Nasiko coding baseline on real work](https://github.com/guglxni/cut-in/issues/17) | [CI-02](https://github.com/guglxni/cut-in/issues/2), [CI-07](https://github.com/guglxni/cut-in/issues/7) |
| CI-18 | M2 | P0 | [#18 Extend native evaluation to a pinned Python pytest layout](https://github.com/guglxni/cut-in/issues/18) | [CI-05](https://github.com/guglxni/cut-in/issues/5), [CI-06](https://github.com/guglxni/cut-in/issues/6), [CI-17](https://github.com/guglxni/cut-in/issues/17) |
| CI-19 | M4 | P1 | [#19 Add reviewed Codex session intake and exact commit linkage](https://github.com/guglxni/cut-in/issues/19) | [CI-05](https://github.com/guglxni/cut-in/issues/5), [CI-17](https://github.com/guglxni/cut-in/issues/17) |
| CI-20 | M4 | P1 | [#20 Measure a linkage or screening yield improvement](https://github.com/guglxni/cut-in/issues/20) | [CI-09](https://github.com/guglxni/cut-in/issues/9), [CI-19](https://github.com/guglxni/cut-in/issues/19) |
| CI-21 | M4 | P1 | [#21 Compare Aider and OpenCode on the same routed model](https://github.com/guglxni/cut-in/issues/21) | [CI-08](https://github.com/guglxni/cut-in/issues/8), [CI-17](https://github.com/guglxni/cut-in/issues/17) |
| CI-22 | M4 | P1 | [#22 Qualify a JavaScript or TypeScript test adapter](https://github.com/guglxni/cut-in/issues/22) | [CI-06](https://github.com/guglxni/cut-in/issues/6), [CI-18](https://github.com/guglxni/cut-in/issues/18) |
| CI-23 | M4 | P2 | [#23 Admit authentic deployed text conversations for A2A evals](https://github.com/guglxni/cut-in/issues/23) | [CI-05](https://github.com/guglxni/cut-in/issues/5), [CI-13](https://github.com/guglxni/cut-in/issues/13) |
| CI-24 | M5 | P1 | [#24 Measure paired uncertainty and repeated-run stability](https://github.com/guglxni/cut-in/issues/24) | [CI-14](https://github.com/guglxni/cut-in/issues/14), [CI-18](https://github.com/guglxni/cut-in/issues/18) |
| CI-25 | M3 | P0 | [#25 Test patch subsets for model handoff and measure held-out outcomes](https://github.com/guglxni/cut-in/issues/25) | [CI-14](https://github.com/guglxni/cut-in/issues/14) |
| CI-26 | M5 | P1 | [#26 Audit cohort contamination and report robustness](https://github.com/guglxni/cut-in/issues/26) | [CI-20](https://github.com/guglxni/cut-in/issues/20), [CI-24](https://github.com/guglxni/cut-in/issues/24) |
| CI-27 | M5 | P1 | [#27 Harden Azure operation, backups and model pointer rollback](https://github.com/guglxni/cut-in/issues/27) | [CI-03](https://github.com/guglxni/cut-in/issues/3), [CI-15](https://github.com/guglxni/cut-in/issues/15) |
| CI-28 | M5 | P2 | [#28 Package a reproducible release and focused Nasiko contribution](https://github.com/guglxni/cut-in/issues/28) | [CI-16](https://github.com/guglxni/cut-in/issues/16), [CI-27](https://github.com/guglxni/cut-in/issues/27) |
