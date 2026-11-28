# Agent instructions for Cut In

Read [PRD](prd.md), [architecture](architecture.md) and the assigned live GitHub issue before writing code. This project tracks the supplied Talk-N-Ops problem statement. Python and pytest replay plus the staged model-switch decision are the first delivery path. [Requirements](REQUIREMENTS.md) · [Unit index](planning/README.md)

## Work one Unit

1. Use `gh issue view <number> --repo guglxni/cut-in` and check its native blockers. Verify dependencies and inspect overlapping work, then select one eligible Unit.
2. Use a branch or independent worktree. Use the AI-DLC v2 harness profile if installed. If unavailable, record the manual evidence described in the repo. [AI-DLC](docs/AIDLC.md)
3. State the bounded objective, acceptance, authority and scope of the Unit. Map design and tests to requirement IDs. Do not expose hidden artifacts or private data.
4. Implement the smallest coherent change. Prefer the native Nasiko pipeline for runner, grading and Router integration. Record real tool and image provenance. Use synthetic fixtures for unit tests and authentic eligible sources for headline claims.
5. Run relevant positive and negative checks. Record exact commands, observed outputs, limits and unavailable evidence. Build and deploy Cut In containers through Azure CLI using ACR and Container Apps upon authorization. Use host dependency and unit checks for development. [Deployment](docs/AZURE_DEPLOYMENT.md)
6. Open a draft PR linked with `Closes #<number>`. Keep maintainers responsible for merge, sharing and staging promotion. [GitHub workflow](docs/GITHUB_WORKFLOW.md)

## Required boundaries

- Route every model invocation through Nasiko Router, including review and rewriting. Verify actual model and complete settled costs.
- Candidate context contains no fix patch, future history, hidden tests, private grader state or broad network access. Grade in a separate no-network environment. Run results are untrusted data.
- Persist source rights and attempt lineage. Never represent an infrastructure or attribution failure as a measured pass, failure, or zero-priced call.
- Freeze cohorts and decision thresholds. Cluster repeats by source. Every reported comparison carries denominators and recorded exclusions.
- Staging pointer updates require an authenticated actor, exact reviewed evidence and atomic compare-and-set. Optional A2A actions use isolated fixture state only.
- Keep raw private sessions, provider credentials, unpublished patches and hidden outputs outside git, model context and GitHub comments.

If this checkout has `graphify-out/graph.json`, query it before broad codebase reads. After changing code run `graphify update .`. Keep generated graph output out of commits.
