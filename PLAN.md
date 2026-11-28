# Full implementation plan

[Live issue index](planning/README.md) · [Unit source](planning/units.json) · [Requirements](REQUIREMENTS.md)

The milestone gates below decide readiness. The GitHub dependency graph defines implementation order. P0 is the event vertical slice, P1 expands the product, and P2 packages or upstreams verified work. Architecture decisions and new requirements belong in PRs or Units.

| Gate | Units | Start condition | Exit evidence |
| --- | --- | --- | --- |
| M1 Foundation | CI-01–CI-06 | Toolchain available | Reproducible checkout, schemas, independent fixture state, one authentic admitted case, checker positive/negative controls |
| M2 Voice and replay | CI-07–CI-11 | Relevant M1 units | Two priced A2A configurations, actual fresh continuations with independent fixture state, recorded interruption and accessible timeline |
| M3 Authorization, release and demo | CI-12–CI-16 | Replay and checks available | Real AgntID decision, approval/compensation, linked report, status-changing staging gate, evidence pack |
| M4 Native eval expansion | CI-17–CI-23 | Base Nasiko replay and genuine commit or session evidence | Python gate, Codex source and audited yield, matched OpenCode/Aider results, hosted call importer |
| M5 Research and operation | CI-24–CI-28 | Valid baseline runs | Reliability, cost escalation, controlled audio, staging operations, verified upstream/report package |

## Work sequence

1. Launch the first router-priced two-arm smoke as soon as the minimal agent exists. It can run while the runner and voice controls are implemented.
2. Build exactly one replayable action domain first. Implement the correct before/after state transitions and tests before animating the comparison. Freeze a real case in parallel with the public synthetic demo fixture.
3. Implement AgntID for one fixture write and the Nasiko approval contract. Confirm exact API configuration against the event environment. Treatment of optional provider-backed intent evaluation is gated by the Nasiko router rule.
4. Compose voice, A2A, fixture replay, grading and evidence into one end-to-end run. Capture reproduction instructions, real numbers and a blocked staging release. Keep both organizer's submission storyboards in [DEMO.md](docs/DEMO.md).
5. Start native coding replay after proving one real baseline task. The language adapter, session importer and second harness can be separate PRs after that common baseline. Couple a voice incident to a code task only when source evidence links them.
6. Run repeat reliability and selective escalation on frozen matched sets. Add richer ElevenLabs audio studies, versioning and ingestion as measurable surfaces. Refresh runbook and upstream PRs last.

## Ownership and gates

- One agent or human owns a Unit at a time. Different Units can proceed when all dependencies are satisfied and their file boundaries are coordinated. Shared contracts, migrations and runtime gateways get explicit coordination.
- Start with CI-01. Read [AGENTS.md](AGENTS.md), use [AI-DLC v2](docs/AIDLC.md), and open draft PRs with issue and requirement links.
- Unit completion requires observed verification, not a description of future tests. A maintained report lists uncovered milestones and unavailable evidence.
- Do not mark a Unit Done by editing status alone. Merge after maintainer review and successful relevant checks. GitHub's closing keywords close the Unit when the PR lands.

## Scope cut decisions

When time runs short, preserve the full M1–M3 evidence path before broadening supported domains. For M4, claim individual directions only after their measured acceptance tests. For M5, an exploratory result should keep its small cohort and uncertainty visible. Keep public submission assets and private real-work evidence separate.

[Repository workflow](docs/GITHUB_WORKFLOW.md) · [Submission](docs/SUBMISSION.md)
