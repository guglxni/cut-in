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
