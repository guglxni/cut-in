# Possible Nasiko contribution (CI-28)

No upstream pull request is open. Opening one needs maintainer authorization.

| Seam | Change | State |
| --- | --- | --- |
| Pytest support | `Language`, spec proposal and log parser in `evals/src/spec.rs` and `testlog.rs` | Not written. Cut In's Python implementation is a reference, not a patch. |
| Optional initial patch | Extra `BatchJob` input applied in `evals/src/agent.rs::script`, failing closed | Not written (owned with CI-25). |

Line references: [seam review](NASIKO_SEAMS.md). Before proposing either: `cargo fmt --all --check`,
`cargo check --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, affected tests.
Contributions are Apache-2.0.
