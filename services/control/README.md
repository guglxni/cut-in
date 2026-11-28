# Control side

Standard library only. Nothing here executes source or candidate code.

```bash
python3 -m unittest discover -s services -t . -v
```

## Intake (CI-05)

`python3 -m services.control.admission <clone> --revision <sha>` screens mainline history.
`Corpus.admit` records the reviewer's rights, issue, ruling and visible probes; every decision stays in
`funnel.jsonl`. `public/` holds candidate-safe tasks, `private/` holds fix lineage (owner-only; run
candidates without access to it). A valid task without both probe kinds is handoff-ineligible.

Evidence: [itsdangerous intake](../../docs/evidence/CI-05_itsdangerous_intake.json).

## Policy gate (CI-15)

`gate.Staging`: `freeze(policy)` → `evaluate(policy_digest, report)` → `promote(evaluation_id, actor,
expected_revision)`. Decisions are `pass`, `block` or `insufficient_evidence` with typed reasons; holds
and refusals leave the pointer unchanged and are recorded. Money is exact decimal. The report shape is
documented in `gate.py` and must be reconciled with CI-14; pointer persistence with CI-03.

Only synthetic, controlled reports have been judged. No paired uncertainty interval is computed.

## Codex sessions (CI-19)

```bash
python3 -m services.control.codex <rollout.jsonl> <repo> --consent-by <who> --consent-scope <what>
```

Dry run. Links only when one commit on the session's branch, after its start commit and within two
hours, explains the edits; anything partial goes to review. `session_backed` entries are counted
apart from public history. Visible-probe authoring is a reviewer decision recorded through
`Corpus.admit`. **No real consented session has been imported**; the format handling is tested only
on hand-written rows.

## Intake yield (CI-20)

`yields.method` runs a method twice per source of a frozen pool; `yields.compare` counts gains and
losses and calls an improvement established only when every gain passed an independent audit.

First measurement ([evidence](../../docs/evidence/CI-20_merged_pr_yield.json)): screening merged pull
requests moved screened candidates from 1 to 9 of 300. **None is audited**, so no improvement is claimed.

## Evidence package (CI-28)

`python3 -m services.control.package spec.json /new/dir` refuses without approval, pins, licence and
reproduce commands, on private paths or likely secrets, and on any "verified" claim lacking packaged
evidence. [One-page draft](../../docs/ONE_PAGER_DRAFT.md) · [upstream plan](../../docs/UPSTREAM.md)
