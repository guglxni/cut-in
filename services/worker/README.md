# Worker side

Runs in an approved batch sandbox, never on the report host. Standard library; the runner image
brings pytest and the project's locked dependencies.

```bash
python3 -m unittest discover -s services -t . -v   # real-runner tests skip without pytest
```

## Hidden grading (CI-06)

`grading.grade(repo, manifest, patch, runner)` rebuilds the canonical base for every run, applies the
complete net patch, adds the private overlay and returns `resolved`, `unresolved`, `invalid` or
`unavailable`. `public_receipt` drops test identities. Use `workspace.net_patch` to compose an
inherited draft with a successor's changes.

Patch policy: candidate edits under `tests/` are removed and counted; build, dependency and runner
files, `probes/`, links, submodules and binaries reject the patch.

Limits:
- `DockerRunner` needs a digest-pinned image on the authorized worker. GitHub CI pulls a published Python base by digest and checks the actual runner on a hosted Linux machine. A synthetic arithmetic repair must fail on the base and pass after the patch, twice each. Each container checks for loopback-only networking, read-only root and checkout mounts, the unprivileged UID, dropped capabilities and no-new-privileges. Project image builds use Azure ACR Tasks.
- The code under test shares the process that writes the test report, so it can forge results.
- `LocalRunner` has no sandbox and is only for code this repository's tests generate.

## Qualification (CI-18)

```bash
python3 -m services.worker.qualify <repo> <base> <fix> --image <name@sha256:…> \
  --probes probes.json --private-out /private/manifest.json
```

Supported: root `pyproject.toml` or `setup.py`, a lock file, `tests/` as the only pytest root,
dependencies baked into the image. Typed reasons cover unsupported layouts, unstable and absent
signals, and probes that overlap the hidden overlay. A warning flags regressions whose only base
signal is a collection error.

The hosted adapter qualified a real Python f-string formatting fix in `asottile/tokenize-rt`. Two runs per stage found **1 FAIL_TO_PASS, 38 PASS_TO_PASS and 0 flaky IDs**. Independent grading returned unresolved for the clean base and resolved for the production fix, twice each. Visible handoff probes, a model draft and a Router charge were absent from this experiment. [Public CI receipts](https://github.com/guglxni/cut-in/actions/runs/46134876789) · [Pinned fix](https://github.com/asottile/tokenize-rt/commit/cb7836bd8cfefaacd84b412a0fba10fcc3b353b8)

## Visible patch selector (CI-09)

On the approved worker, pass the frozen checkpoint, cheap draft, and eligible public suite from qualification. The worker binds the raw draft SHA-256, SHA-256 of the ASCII Git tree object ID, suite digest and immutable image digest before it dispatches a test. The supported grouping and bound versions are `whole-files-v1` and `groups3-repeats2-v1`.

```bash
python -m services.worker.subsets "$REPO" "$BASE_COMMIT" checkpoint.json draft.patch visible-suite.json \
  --image "$WORKER_IMAGE" --selected-out "$PRIVATE_DIR/selected.patch"
```

One file forms one group. Alphabetic path order fixes group IDs. The worker runs each public vector twice per subset, with a fresh checkout and a 90-second CLI timeout per execution. Interacting files can win together. Missing observations, collection errors, resource limits and inconsistent repeats prevent selection. The public output contains contract-compatible identities, vectors, reasons and the selection digest. Only the private file receives inherited code. The controlled hosted example restores addition while dropping a label regression. A paid model draft with a reviewed visible probe suite is needed for a real handoff result.

## Native baseline (CI-17)

```bash
python3 -m services.worker.native_baseline --out /private/1 --session <consented-session-id>
python3 -m services.worker.native_baseline --out /private/2 --dataset <id> --reference <cfg> --candidate <cfg>
python3 -m services.worker.native_baseline --out /private/3 --run <run-id>
```

[Source seam review](../../docs/NASIKO_SEAMS.md). **No native run has been performed**: no workspace,
CLI or priced configs were available.

## Runner comparison (CI-21)

`agents.run_agent("aider"|"opencode", repo, envelope, network, initial_patch)` then
`grading.grade` and `agents.compare`. A comparison is refused as a claim while the observed model or
Router price is missing. Aider has no step limit, so only the wall limit is equal; that difference is
reported.

**No paid or containerized run has happened.** The agent script is tested with stub executables; the
OpenCode and Aider configurations are unverified against a live Router.

## npm layout (CI-22)

`--layout npm-node-test`: one npm project with `package-lock.json`, `scripts.test` using
`node --test`, tests under `tests/` named `*.test.{js,mjs,cjs,ts,mts}`, dependencies baked into the
image at `/node_modules`. TypeScript only where Node strips types (no enums or build step). Not
supported: Jest, Vitest, Mocha, workspaces, bundlers.

The genuine dotted-prerelease repair in `npm/node-semver` returned `no_tests_directory`, `unlocked_dependencies` and `unsupported_test_runner` on two independent checks. A supported public Node project supplied a separate runner control. Its original arithmetic suite passed 16/16 twice. Changing one return value produced 15 passes and one failure twice. These are adapter measurements. The npm task remains ineligible. [Acceptance run](https://github.com/guglxni/cut-in/actions/runs/46134876789) · [Semver change](https://github.com/npm/node-semver/commit/bea6028694a75e840f48b288ac019e9644cfe6e8)

## Worker network and image builds

Build worker images in Azure Container Registry using Azure CLI. Supply the resulting immutable digest on the worker host. The grading container has networking disabled. An authorized paid coding runner requires a dedicated internal Docker bridge containing only its scoped Nasiko Router proxy and worker. A network with outbound internet access fails the launch check. The report application's [Azure release workflow](../../docs/AZURE_DEPLOYMENT.md) uses its own image and identity.
