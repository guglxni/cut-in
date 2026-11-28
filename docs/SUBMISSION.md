# Submission and review checklist

The baseline is the organizer-provided Talk-N-Ops problem statement titled *Is a Cheaper Model Good Enough for Your Work?* We used the local official document to scope the project. The private distribution copy remains outside git.

## Talk-N-Ops

- [ ] Repository or upstream PR that runs against Nasiko. A useful native PR is preferred when ready.
- [ ] Actual eval report showing source-session counts, accepted tasks, resolved rate and actual router cost per task for each model, plus a one-line evidence-based conclusion.
- [ ] Demo video of 3 minutes or less showing input through report.
- [ ] One page explaining chosen directions, implementation, grading trustworthiness, and remaining failures.
- [ ] Reviewer evidence for model switching being blocked if claiming the bonus.
- [ ] Keep all evaluated model calls on the Nasiko LLM Router. Confirm treatment of speech, hosted grading and optional intent classifiers before counting them.
- [ ] All submission code written during the event, with existing libraries and Nasiko allowed by the brief. No API keys, hidden assertions or private raw sessions in published material.
- [ ] Report reach 25%, trustworthy results 25%, real numbers 20%, engineering 20%, demo/clarity 10% as rubric, with eligible extension units backed by actual runs. Teams are 1–4 per the official document.

[Event listing](https://luma.com/nasiko-kn7b) · [Nasiko eval docs](https://github.com/Nasiko-Labs/nasiko/blob/main/docs/EVALS.md)

## AgntID

- [ ] Individual work and verified AgntID usage. Show one meaningful authorized operation and one rejected operation.
- [ ] Target Best Real-World Agent Security Use Case. Include intent examples only for features exercised under the configured runtime.
- [ ] Submit an accessible recording no longer than 3 minutes and the required project details. The official guide listed 3 p.m. IST on 2026-11-28 for this event.
- [ ] Confirm cross-submission eligibility with organizers before using the same work in both. The public rules do not resolve it.

[AgntID organizer guide](https://agntid-ai.github.io/agntid-hackathon/nov-28/) · [Submission form](https://docs.google.com/forms/d/e/1FAIpQLScKFrIeHf56iyybDLAzGpvITOEdV0piJar22AAPlxUlrf0PDg/viewform)

## One-page evidence outline

1. Problem and exact directions.
2. Source cases, consent, admission, matching, and pricing.
3. Validation including hidden rules, fresh fixture state and outcome checks.
4. Results with denominators and trace references.
5. Staging model-switch verdict and remaining scope.
6. Reproduction commands and links to the hardest failures.

[Full plan](../PLAN.md) · [Demo](DEMO.md) · [Report algebra](EVAL_MATH.md)
