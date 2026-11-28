# Rich console formatting repair

Nasiko's native task gate qualified Rich's repair for splitting a terminal segment at a display-cell boundary in mixed-width text. The unfixed code failed one upstream regression test. The fixed code passed that test and all 51 preservation tests, twice. This is one public, deterministic source repair. It supplies task-level evidence for the open priced replay work in [Cut In #57](https://github.com/guglxni/cut-in/issues/57).

| Checkout and suite | Repetitions | Pytest observations per run |
| --- | ---: | --- |
| First parent with its original tests | 1 | 49 passed |
| First parent with the upstream test changes | 2 | 1 failed, 51 passed |
| Merged fix with the upstream test changes | 2 | 52 passed |

The sole fail-to-pass ID was `tests/test_segment.py::test_split_cells_mixed`. The native Rust parser accepted every recorded node ID. The gate found zero flaky tests. The native grader returned unresolved for the empty patch and resolved for the upstream fix. The five summaries preserve the original pytest outcome lines and include both process exit codes. A fresh Git archive supplied every checkout. [Observed summaries](observations/) · [Native gate and grade output](native-result.txt)

## Source and environment

- Will McGugan and the Rich contributors published the repair in Rich PR #3506. The base is its first parent `4101991898ee7a09fe1706daca24af5e1e054862`, and the fix is `d5dcc74d0255d3dbcbb9f0bba208bdde2e40ec54`. The upstream change edits `rich/segment.py`, `tests/test_segment.py` and the changelog. Rich uses the MIT license. [Original PR](https://github.com/Textualize/rich/pull/3506) · [Base](https://github.com/Textualize/rich/tree/4101991898ee7a09fe1706daca24af5e1e054862) · [Fixed commit](https://github.com/Textualize/rich/commit/d5dcc74d0255d3dbcbb9f0bba208bdde2e40ec54) · [License](https://github.com/Textualize/rich/blob/4101991898ee7a09fe1706daca24af5e1e054862/LICENSE)
- The measured host used ARM64 macOS, CPython 3.12.14, pytest 7.4.4 and rustc 1.96.0. All seven wheels used by the scoped test were installed by version and SHA-256 from the unchanged base's Poetry lock. The capture script also checks their installed versions. Plugin autoload was disabled. [Wheel requirements](wheels.txt) · [Upstream lock](https://github.com/Textualize/rich/blob/4101991898ee7a09fe1706daca24af5e1e054862/poetry.lock)
- The Nasiko fork revision is `55655be5257a9896fad5296d348ddb0b60528f52`. The Rust bridge calls the native spec proposal, protected-path check, diff split, test scope, production pytest parser, task reproducibility gate and grader. Its proposed image was `python:3.12-slim-trixie`. The actual test processes ran on the host. Full Poetry image installation, container isolation, session harvest, dataset screening and server import were outside this run. There were no model calls or Router charges. Model comparison and savings remain unmeasured. [Pinned native source](https://github.com/guglxni/cut-in/tree/55655be5257a9896fad5296d348ddb0b60528f52/evals/src) · [Rust bridge](bridge.rs)

## Reproduce

Run these commands from this evidence directory with Git, Python 3.12 and the Rust toolchain installed. Use a temporary directory for source checkouts and dependency installation.

```sh
EVIDENCE="$PWD"
WORK="$(mktemp -d)"
git clone --quiet --branch v13.9.4 --depth 85 https://github.com/Textualize/rich.git "$WORK/rich"
git -C "$WORK/rich" rev-parse d5dcc74d0255d3dbcbb9f0bba208bdde2e40ec54^1
python3.12 -m venv "$WORK/venv"
"$WORK/venv/bin/python" observe.py "$WORK/rich" wheels > "$WORK/wheels.txt"
diff wheels.txt "$WORK/wheels.txt"
"$WORK/venv/bin/python" -m pip install --require-hashes --only-binary=:all: --no-deps -r "$WORK/wheels.txt"
"$WORK/venv/bin/python" observe.py "$WORK/rich" capture "$WORK/observations"
diff -ru observations "$WORK/observations"
```

Build the bridge as an example of the pinned Nasiko crate. Cargo can refresh the workspace lock in this disposable checkout. The Rust source stays pinned. The command prints the spec's image and scope, five parser counts, the gate verdict and both patch grades.

```sh
git init -q "$WORK/nasiko"
git -C "$WORK/nasiko" fetch --quiet --depth 1 https://github.com/guglxni/cut-in.git 55655be5257a9896fad5296d348ddb0b60528f52
git -C "$WORK/nasiko" checkout --quiet --detach FETCH_HEAD
mkdir -p "$WORK/nasiko/evals/examples"
cp bridge.rs "$WORK/nasiko/evals/examples/rich_repair.rs"
cargo run --quiet --manifest-path "$WORK/nasiko/Cargo.toml" -p nasiko-evals --example rich_repair -- "$WORK/rich" "$WORK/observations" > "$WORK/native-result.txt"
diff "$EVIDENCE/native-result.txt" "$WORK/native-result.txt"
```
