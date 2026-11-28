# Cut In: one page (draft, not for submission)

**Question.** Does a stronger model do better when it inherits only the tested part of a cheaper
model's patch, its whole draft, or nothing?

**Built so far (CI-05, 06, 15, 17–22, 27, 28).**

- Intake from git history with typed rejections, and consented Codex session linkage.
- Repeated pytest and `node:test` qualification with visible probes kept apart from hidden checks.
- Hidden grading of the net patch from a clean base, in a no-network container definition.
- A frozen-policy gate with exact decimal costs and a compare-and-set staging pointer.
- Runner comparison harness, rollback tools, evidence packaging.

**How selection and grading stay separate.** Probes live under `probes/` and are rejected if they
overlap the hidden overlay. The public task holds no fix commit or test path. Candidates cannot edit
tests or the harness.

**What was measured.** Screening 300 mainline commits of `pallets/itsdangerous`: screening merged pull
requests as first-parent diffs raised screened candidates from 1 to 9. None is audited or qualified.

**What has not happened.** No model was run. No Router price exists. No real repository was qualified.
No container isolation was exercised. No Nasiko run, no cloud deployment. The subset selector (CI-09),
matched continuations (CI-25) and the UI (CI-11) are not part of this work.

**Known weaknesses.** Code under test can forge its own test report. Public history may be familiar
to evaluated models. The report and record formats are provisional until CI-02 and CI-14.
