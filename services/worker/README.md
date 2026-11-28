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

Not done: no real repository has been qualified (no container runtime was available, and downloaded
code was not executed on the host). The Nasiko-native Rust extension is not written.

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

Verified with the repository-pinned Node 22.23.1 on synthetic projects. **No real JS or TS repository has been qualified**
(a qualified ACR-built runner and reviewed source are required). This says nothing
about other languages' coverage.

## Worker network and image builds

Build worker images in Azure Container Registry using Azure CLI. Supply the resulting immutable digest on the worker host. The grading container has networking disabled. An authorized paid coding runner requires a dedicated internal Docker bridge containing only its scoped Nasiko Router proxy and worker. A network with outbound internet access fails the launch check. The report application's [Azure release workflow](../../docs/AZURE_DEPLOYMENT.md) uses its own image and identity.
