# Cut In architecture

Nasiko runs qualification, coding attempts and Router billing. Cut In adds Python support and evaluates which parts of a cheap draft the stronger agent should inherit. The report API runs in Azure Container Apps. Agent code and probes run in separate approved Nasiko worker sandboxes.

```mermaid
flowchart LR
  S[Real fix history] --> Q[Nasiko repeated pytest qualification]
  Q --> V[Visible task and probe manifest]
  Q --> H[Private hidden grader manifest]
  V --> R[Bounded cheap OpenCode draft]
  R --> P[Fresh no-network subset probes]
  P --> T[Select a tested patch variant]
  R --> F[Premium from full draft]
  T --> A[Premium from tested subset]
  V --> C[Premium from clean base]
  F --> G[Fresh offline hidden grade]
  A --> G
  C --> G
  H --> G
  N[Nasiko Router ledger] --> E[Immutable report]
  R -->|Model calls| N
  F --> N
  A --> N
  C --> N
  G --> E
  P --> E
  E --> D[Patch explorer and staging policy]
```

## Services

| Component | Initial implementation | Trust boundary |
| --- | --- | --- |
| Native Nasiko extension | pytest spec/split/gate and optional initial patch in batch run | Trusted worker reconstructs immutable inputs and validates paths. OpenCode receives visible state and scoped Router access. |
| Subset worker | Canonical group and variant materialization with frozen visible probes | Separate fresh workdir per variant. Candidate draft cannot change the runner or probe definitions. Network disabled. |
| Grader | Native hidden grading from canonical base | Private manifest and fixed/reference artifacts stay isolated. Apply the final net patch and hidden overlay in a fresh no-network container. |
| Control API at `services/control` | Attempt, variant, evidence adapter, immutable report and staging revision | No execution of generated code. Store authorized references and typed provenance. |
| Browser at `apps/web` | Probe matrix, three-start comparison, trace drill-down and release decision | Typed redacted views. Matrix selection is read-only. Live probe execution has an explicit permission and its own run ID. |
| Optional deployed text A2A | `services/tools` and Nasiko agent adapter | Independent cohort. Nasiko A2A and Router run the reviewer and preserve attribution. AgntID enforces the protected fixture action under a fresh task. The fixture keeps exact approval and state checks. [Combined path](docs/AGNTID_NASIKO_INTEGRATION.md) |
| Azure deployment | ACR remote build and digest-addressed Azure Container Apps revision | Separate from batch runners. Managed identity pulls the report/API image, with read-only evidence exposure where configured. |

## Artifact lineage

The public task binds the canonical base, visible prompt, probe manifest and execution limits. Intake retains the private source and reference context separately. Checkpoint identity combines the cheap attempt, canonical patch and grouping version. A variant's identity combines ordered groups, patch and verified input versions. A retry recreates the same inputs in a clean checkout and appends a new execution record. Never replace a prior decision silently.

For the three premium arms hold model, neutral prompt, tool envelope and remaining budget fixed. Use the canonical full operation patch from the untouched base for grading, including inherited changes. Passing only a suffix diff would give the grader the wrong code state. Verify observed model and cost for every charged step. Use stable aliases and references for sharing, with raw sessions and hidden artifacts retained under private access.

## Release authority

Only a maintainer can apply a qualifying frozen handoff policy. The policy declaration includes its selector, applicability, fallback and reference behavior. The staged record binds its digest, exact candidate and reference, corpus, budget, report and evidence digests. A write checks authorization and expected pointer revision atomically. Application image rollback and policy pointer rollback are recorded separately. [Contracts](docs/API_CONTRACT.md) · [Handoff protocol](docs/PATCH_HANDOFF.md) · [Azure](docs/AZURE_DEPLOYMENT.md)
