# Cut In proposal

**How much of a real fix can the cheap model do before the expensive model takes over?**

Cut In runs a cheap model on a real Python issue through Nasiko. It tests small subsets of the resulting patch to separate helpful changes from those that break existing behavior. A stronger model then tries the same repair from three starting points, the full draft, a tested subset, and a clean checkout. Each continuation receives an independent hidden grade and a settled Router bill.

A judge can toggle a patch group and see the behavior flip on an observed variant. They can trace the selected code into the successor run, verify the hidden outcome and compare the actual charges. A tested subset can still fail the independent grade. That outcome explains the limits of the visible tests and prevents a weak policy from reaching staging.

Run a real paired baseline first. A matched pilot demonstrates the mechanism, and a held-out cohort determines which handoff policy earns a staging recommendation. The approach combines controlled change isolation, independent program-repair tests, and matched handoff evaluation. The organizer submission adds pytest reach, reports results from real work, and ties measured policy quality and cost to a staging decision. [Research-backed design](docs/PATCH_HANDOFF.md) · [Three-minute demo](docs/DEMO.md) · [Delivery plan](PLAN.md)
