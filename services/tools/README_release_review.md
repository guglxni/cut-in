# AgntID release-reviewer track (CI-12)

Scenario: [docs/AGNTID_TRACK.md](../../docs/AGNTID_TRACK.md). AgntID is required on the release path (#63). Reached from a Nasiko agent through Nasiko's MCP gateway with `gateway.py`: [docs/AGNTID_NASIKO_GATEWAY.md](../../docs/AGNTID_NASIKO_GATEWAY.md).

```bash
# agntid-sdk is not on PyPI; install the pinned source
pip install "git+https://github.com/AGNTID-AI/agntid-python.git@69556717061960ca610051076f341288412ee50d" fastmcp
```

`release_review.build_server(service)` exposes `read_report`, `evaluate_policy`, a simulated
`stage_policy` on a fixture pointer, and `propose_model_switch` (CI-37), which moves a synthetic
default-model pointer only for the configured run and candidate whose `nasiko eval gate --json`
verdict is `pass`. Given that decision, `run_scenario` adds a review-only and an authorized switch row. Register it behind the AgntID proxy, then run
`intent_scenario.run_scenario(lambda: agntid.AgntidMCPClient(url, access_token=…), service, …)`.
Use a fresh service and store for each run.

**No real AgntID decision has been recorded.** The comparison logic is tested with a fake runtime; the
real SDK was exercised only against the tool server with no proxy, where it makes no claim.

The trusted operator binds the run ID, candidate and frozen fixture policy digest to its native gate JSON at ingestion. The operator must regenerate older gate decisions before preparing a new promotion. Ingestion and the pointer write both require the current `paired_chernoff_bonferroni_v1` method. The server stores the immutable decision and links each pointer revision to its digest. Replaying a used decision is refused. Rollback preserves the historical candidate and decision linkage.
