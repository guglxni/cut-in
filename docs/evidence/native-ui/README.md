# Nasiko Evals walkthrough

The 17-second recording follows four generated sessions into a mixed Python and Rust dataset, compares two models, and opens Decision. The seed has no settled Router prices. Decision reports insufficient evidence and gives the missing price as its reason. All names, sessions, models and outcomes in this recording come from Nasiko’s mock service.

[Watch the walkthrough](walkthrough.mp4) · [Read the Decision screen](decision.png)

| Evals Dataset | Light | Dark |
| --- | --- | --- |
| Before, pinned Nasiko `f9ad869d` | [Before in light mode](before-light.png) | [Before in dark mode](before-dark.png) |
| After, Cut In integration `89f87453` | [After in light mode](after-light.png) | [After in dark mode](after-dark.png) |

Both checkouts ran their locked pnpm workspaces and the OSS Vite app on loopback. Headless Firefox captured the same three billing sessions and one platform session, at 1440 × 1000, with the application’s light and dark themes. In the revised view, the dataset heading names both languages and each task shows its own language and eligibility. The fourth step opens after a completed comparison that includes two models. The verdict and its explanation remain readable without color.

The paired Rust decision tests cover cost-only blocks, missing prices, unfinished runs and repeated attempt records. The UI tests exercise pass, block and insufficient evidence. A live model recommendation requires an authorized Nasiko workspace and a priced run. [Native Decision PR](https://github.com/guglxni/cut-in/pull/80) · [Cohort evidence issue](https://github.com/guglxni/cut-in/issues/57)
