# Nasiko checkouts and integration

The organizer's scope is Nasiko replay evals, its LLM Router and, for the optional deployed-agent track, its native A2A surface. Use the pinned source to confirm runtime behavior before adding adapters.

| Upstream | Reference | Purpose |
| --- | --- | --- |
| [Nasiko-Labs/nasiko](https://github.com/Nasiko-Labs/nasiko) | `f9ad869d9940d1dd9fbf225612186bcc5df066e9` | Evaluator, Router, batch and A2A |
| [pallets/itsdangerous](https://github.com/pallets/itsdangerous) | `672971d66a2ef9f85151e53283113f33d642dabd` | Candidate for public pytest history. Qualification decides actual eligibility. |
| [anomalyco/opencode](https://github.com/anomalyco/opencode) | `eeeeaa0db3c18567bccbd2fca68b9cc6fe6227ee` | Runner reference. Record Nasiko's actual harness image and OpenCode version. |
| [Aider-AI/aider](https://github.com/Aider-AI/aider) | `5dc9490bb35f9729ef2c95d00a19ccd30c26339c` | Optional second runner |
| [SWE-bench/SWE-bench](https://github.com/SWE-bench/SWE-bench) | `02e7a74ffd0b707aab73d203fe87bdc7c76afc8e` | Qualification reference |
| [awslabs/aidlc-workflows](https://github.com/awslabs/aidlc-workflows) | [v2.11.5](https://github.com/awslabs/aidlc-workflows/releases/tag/v2.11.5) | Implementation workflow |

## Clone and verify

Run from a parent workspace outside the Cut In root. Clone only the upstreams needed for the assigned Unit. Check pinned sources and licenses before executing their code.

```bash
gh auth status
gh repo clone guglxni/cut-in
mkdir -p cut-in-upstream

clone_pinned() {
  local slug="$1" dest="$2" revision="$3"
  gh api "repos/$slug/commits/$revision" --jq .sha || return 1
  gh repo clone "$slug" "$dest" -- --filter=blob:none || return 1
  git -C "$dest" checkout --detach "$revision"
}

clone_pinned Nasiko-Labs/nasiko cut-in-upstream/nasiko f9ad869d9940d1dd9fbf225612186bcc5df066e9
clone_pinned pallets/itsdangerous cut-in-upstream/itsdangerous 672971d66a2ef9f85151e53283113f33d642dabd
```

A native contribution starts on a branch from the reviewed Nasiko base. Run `cargo fmt --all --check`, `cargo check --workspace`, `cargo clippy --workspace --all-targets -- -D warnings` and relevant tests. Adjust for the actual workspace and document any pre-existing failures. Fork or submit an external PR with owner approval. [Nasiko contributing](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/CONTRIBUTING.md) · [Clean code guide](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/docs/CLEAN_CODE_GUIDE.md)

## Establish a priced native baseline

Use the [CI-07 preflight runbook](NASIKO_PREFLIGHT.md) to verify the two distinct Router configurations, worker evidence and actual settled traces.

1. Connect to an approved Nasiko workspace with evals enabled, GitHub access to intended source work and an authorized batch runtime. Use its real connection command. The upstream quickstart describes a Compose reference deployment and Rust tooling. Cut In's deployment path builds and deploys with Azure CLI. Use the approved hosted Nasiko endpoint until the team provisions and qualifies any alternate worker environment. [Nasiko Evals guide](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/docs/EVALS.md) · [Azure CLI runbook](AZURE_DEPLOYMENT.md)
2. Set up a priced config per model in Nasiko, with unintended fallbacks disabled. Verify the actual observed model and price for both. Keep provider keys in Nasiko's server-side secrets.
3. Review rights before syncing any session data. Run harness detection and inspect eligible records. Native commands below are for an authorized workspace, source and dataset. One supported native replay validates the baseline. Python and public-history ingestion require the corresponding extension or a verified existing import path.
4. Save dataset ID, run ID, exact configs, image/runner versions, qualification log references and redacted Router ledger links. Verify attempt linkage before exposing modeled savings.

```bash
nasiko eval harnesses
nasiko eval sessions --harness claude --limit 20
nasiko eval datasets create --session <approved-session-id> --wait
nasiko eval tasks <dataset-id>
nasiko eval runs create --dataset <dataset-id> --model <reference-config> --model <candidate-config> --wait
nasiko eval report <run-id> --format md
nasiko eval report <run-id> --format json
```

| Extension | Study in Nasiko |
| --- | --- |
| Build/test detection and stable split | `evals/src/spec.rs`, `patch.rs`, `gate.rs`, `testlog.rs` |
| Sessions, linkage and review | `evals/src/session/`, `link.rs`, `harvest.rs`, `screen.rs` |
| Runner, network and grading | `evals/src/agent.rs`, `opencode.rs`, `server/src/evals/`, `runtime/src/batch.rs` |
| Costs and reports | `evals/src/report.rs`, `cost.rs`, `docs/TOKEN_ATTRIBUTION.md` |

[Nasiko pinned source tree](https://github.com/Nasiko-Labs/nasiko/tree/f9ad869d9940d1dd9fbf225612186bcc5df066e9) · [Router attribution contract](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/docs/TOKEN_ATTRIBUTION.md)

## Handoff integration

Start after one priced Python pair and artifact lineage are verified. The pinned runner captures `raw.patch` after a bounded OpenCode batch. Preserve native behavior where no initial patch is provided. Implement reviewed construction of a fresh workdir plus optional canonical starting patch. Capture the complete net output from the base, with the inherited patch included. Validate unsupported paths and scope before a model runs.

Run CI-09's public probes in the authorized batch environment without network. CI-25 starts three separately attributed premium continuations with the same config, prompt and budget. Check actual image and model identity. Apply the same private overlay to all terminal patches from the canonical base. Use native Router charge rows. [Pinned runner capture](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/evals/src/agent.rs) · [Handoff design](PATCH_HANDOFF.md)

## Optional text A2A proof

Select a real consented or public text interaction with a verifiable expected outcome. Use the Nasiko workspace's documented A2A route and exact agent/version. Preserve actual trace linkage into Router and tool calls. Replay the input against two candidate revisions with independent text sessions and isolated fixture state. Use server-side identity and Nasiko's supported permission or human approval flow for any protected sandbox write. Grade with independent state and action checks. Publish this report separately from coding results. [A2A protocol](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/docs/A2A_PROTOCOL.md)

For the separate AgntID intent track, use the invitation's approved runtime and the verified [SDK repo](https://github.com/AGNTID-AI/agntid-python). The pinned example is a reference for wiring a narrowly scoped fixture tool. Keep it external to the core Nasiko build.

```bash
clone_pinned AGNTID-AI/agntid-python cut-in-upstream/agntid-python 69556717061960ca610051076f341288412ee50d
```

[AgntID event scenario](AGNTID_TRACK.md) · [SDK capability mapping, A2A approval and real verification](AGNTID_NASIKO_INTEGRATION.md)
