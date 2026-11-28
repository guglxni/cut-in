# Fixture tools (CI-04)

Synthetic booking and notification tools for replays. Standard library only, no network, nothing is sent.

```bash
python3 -m unittest discover -s services -t . -v
```

One SQLite file per attempt. Tools only propose; `commit` is the single mutation path and, in one
transaction, checks actor, approval of the exact proposal digest, intent revision, resource version,
expiry and idempotency key, then writes state and its event together. Refusals raise `Rejected`
with a `reason` code and record `action.denied`.

Limits:

- `actor` and `approver` are trusted inputs; the caller must authenticate them.
- Schema and event shapes follow [the proposed contract](../../docs/API_CONTRACT.md) and are local until CI-02/CI-03 land.
- Notifications stop in `outbox`; there is no delivery worker. Compensation lists queued notices as unresolved.

## Optional text pair (CI-13)

`a2a_pair.run_pair` gives each revision a new conversation and fixture, grades committed effects with
`grader.py`, and is comparable only with both arms graded and priced. **No real agent, Nasiko route or
Router price has been used.**

## Fixture evidence on the public replay cursor

Each optional text arm exports `event_refs` with the shared CI-03 fields `cursor`, `kind`, `ref` and `digest`. Cursors are scoped to that attempt. The digest covers the exact stored event-body bytes. Recipients, booking details, approval contents and raw tool arguments stay in the attempt database. Existing databases use the same projection on read.
