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
- `DockerRunner` needs a digest-pinned, locally present image. Its isolation flags are asserted by a
  unit test but have **not** been exercised against a running Docker daemon.
- The code under test shares the process that writes the test report, so it can forge results.
- `LocalRunner` has no sandbox and is only for code this repository's tests generate.
