# Cut In architecture

Nasiko runs evaluation jobs, coding attempts and the LLM Router. Cut In qualifies Python cases, normalizes evidence for the report, and owns a staging model pointer. CI uses host checks. Cut In's Docker image is built in Azure Container Registry and deployed via the Azure CLI to Azure Container Apps.

```mermaid
flowchart LR
  S[Consented sessions or public commit history] --> I[Source admission and pytest adapter]
  I --> Q[Nasiko repeated base and fix gate]
  Q --> C[Candidate-visible frozen task]
  Q --> H[Private grader overlay]
  C --> R[Fresh Nasiko OpenCode attempts]
  R -->|Model calls| N[Nasiko LLM Router]
  R -->|Patch| G[Fresh isolated grader]
  H --> G
  N --> E[Settled cost evidence]
  G --> E
  E --> B[Paired report and loss drill-down]
  B --> P[Staging policy and compare-and-set]
```

## Build boundary

| Component | Initial path | Contract |
| --- | --- | --- |
| Nasiko extension | Fork or focused upstream PR, based on a reviewed commit | Native evaluator detection, gate and batch support. Record supported paths in test fixtures. |
| Web | `apps/web` | React, accessible filtering and evidence navigation. Render resolved, unresolved, invalid and unavailable distinctly. |
| Control | `services/control` | FastAPI, versioned request/response models, persistent evaluation/evidence state and staging pointer. |
| Optional text A2A | `services/tools` and adapters | Authorized isolated fixture tools, canonical text conversation input, independent grader. |
| Report ingestion | Control with Nasiko adapter | Treat run manifests and transcripts as data. Preserve provenance and explicit unknown states. |
| Operational runtime | ACR remote build and Azure Container Apps | Commit-addressed source archive, digest-addressed deployment, separate secure state services. |

The public task manifest records the base, issue, adapter, runner and work bounds. The private manifest records the reference fix digest, hidden overlay, test IDs and replay acceptance. A candidate gets a clean base populated from a snapshot without source history or grader mounts. Candidate patches are artifacts and are never applied to the shared checkout. The grader receives the candidate patch only after the attempt and uses a separate environment and test policy.

Install dependencies into controlled images ahead of qualification. Publish immutable runner and test image digests to the evidence manifest. Use namespaced run outputs and input digests for deduplication. No evaluator can overwrite an existing verdict in place. New evidence creates a new report revision. Read views may filter without mutating the frozen run.

## Patch handoff experiment

An optional initial patch on the Nasiko batch input lets a fresh OpenCode run start from a reconstructed checkout. A bounded worker evaluates canonical subsets of a cheap draft with the frozen visible probe suite. Store subset hashes and statuses separately from the independent hidden grade. Candidate processes receive the same neutral task prompt and one starting state. The report and staging policy bind to the exact checkpoint, model configs and evidence manifests. [Implementation and evaluation design](docs/PATCH_HANDOFF.md)

## Authority

- Admission operators can approve source provenance and import policies. Runners can read task inputs and call the Router with attempt-scoped configuration. Graders can read their overlay and write verdicts.
- Cut In stores redacted evidence references and calculated aggregates. Nasiko Router remains the authority on model identity and priced usage. Treat suspected duplicates and unlinked events as unavailable until reconciled.
- Only an authenticated maintainer can apply a passing recommendation. Test with a staging pointer and independent concurrent writes. The pointer stores exactly the reviewed revision and advances atomically.
- Optional text A2A uses Nasiko direct-agent routing and an explicit fixture identity. Clone state into each attempt. Capture process failure, authorization and durable outcome independently from the model's reply.

## Operational assumptions

The app image serves the report and control API. Nasiko evaluation workers need an authorized batch runtime that enforces the required sandbox isolation. Connect to an approved Nasiko workspace first. Treat self-hosting Nasiko's worker stack in Azure as a separate design that must prove native sandbox and identity behavior. Use Azure CLI for Cut In deployments. Run live price and deployment verification only against approved targets.

[API contract](docs/API_CONTRACT.md) · [Nasiko integration](docs/INTEGRATIONS.md) · [Azure deployment](docs/AZURE_DEPLOYMENT.md)
