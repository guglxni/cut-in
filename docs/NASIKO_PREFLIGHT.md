# Verify two Nasiko Router configurations

CI-07 distinguishes a priced configuration shown in the UI, a completed call, and a reconciled settled Router receipt. The goal is observed, attributable execution for a cheap producer and a premium successor with no fallback between them. The evidence checker reads a redacted packet locally. It never sends model calls or authenticates a manually supplied export.

## Confirm and run with an approved workspace

1. Use the authorized Nasiko workspace and instance's matching CLI. Record server, CLI and runner versions, eval availability and its access diagnostics. Run `nasiko eval harnesses`. A connected harness alone does not prove worker execution. Retain a verified worker run or an administrator-approved worker-readiness detail and version.
2. Inspect the workspace's LLM configurations in Settings → LLM router or `GET /api/llm-configs`. Pin two actual config IDs and their expected effective model identifiers. Record the exact model/provider naming visible in trusted Router records. Use distinct models and verify fallback policy. Keep all configuration above credentials in the project's private evidence store.
3. Use a workspace-approved preflight with a bounded budget. The pinned native eval runner issues a priced preflight per config before replay. If this is the available entry point, use one already-approved dataset with only the intended eligible task. Include both the preflight and subsequent attempts in the approved spend. Verify commands against the installed CLI.

```bash
nasiko eval harnesses
nasiko eval tasks <approved-one-task-dataset>
nasiko eval runs create --dataset <approved-one-task-dataset> \
  --model <cheap-config-id> --model <premium-config-id> --wait
nasiko eval report <observed-run-id> --format json
```

4. Capture the actual preflight flow/trace and associated Router `trace_usage` records through the workspace's authorized audit surface. Match config and effective model to each expected arm and reconcile unique settled charges. The native usage endpoint `GET /api/evals/usage?run=...` documents replay-attempt totals. Verify that a record is specifically linked to a preflight before using it as preflight evidence. When the workspace does not expose individual preflight trace/ledger references, report that evidence as unavailable. `POST /api/evals/price` prices token counts the Router never saw and cannot serve as an observed preflight receipt.
5. Verify the provenance and access rights of original receipts, then record a redacted v1 packet. A synthetic test or calculated value stays a synthetic test. Keep original receipts out of git.

[Pinned Nasiko evals guide](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/docs/EVALS.md) · [Native usage and price handlers](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/server/src/evals/mod.rs) · [Router attribution](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/docs/TOKEN_ATTRIBUTION.md)

## Evidence packet and offline verification

Follow the [synthetic example](../contracts/examples/nasiko-preflight-v1.json). Use opaque workspace, run, trace and ledger references. Set `source` to `router_export` only after inspecting the authorized receipts. Include a worker readiness reference, expected config/model per arm, completed trace with observed identifiers and fallback state, and the matched price rows. Enter exact USD decimal strings preserving source precision. Uncertain, estimated, unmatched or missing prices fail closed.

```bash
uv sync --project services/control --python "$(cat .python-version)" --locked
PYTHONPATH=services/control services/control/.venv/bin/python \
  -m cut_in_control.nasiko_preflight /path/to/redacted-evidence.json
```

| Exit | Meaning |
| --- | --- |
| 0 | Structurally complete operator export for provenance review. |
| 1 | Incomplete evidence or contradictory identities, harness or ledger rows. |
| 2 | File unreadable or packet shape invalid. |
| 3 | Complete synthetic fixture. |

The output excludes prompts, credentials and extra fields. A confirmed zero comes from an explicitly settled row. A wrong effective model, missing record, duplicate ledger ID, or unknown fallback gets a distinct unavailable reason. CI and fixtures exercise the guardrails without incurring provider charges. [Integration setup](INTEGRATIONS.md) · [Experiment protocol](EXPERIMENT_PROTOCOL.md)
