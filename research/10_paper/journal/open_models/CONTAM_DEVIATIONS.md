# CONTAM deviations log (append-only)

## CD1 (2026-12-05, before any contamination run): metadata built earlier than the plan's wording
- **What the plan says.** `CONTAM_PLAN.md` says the supervisor builds the commit metadata "after the runs".
- **What happened.** It was built on 2026-12-05, before any contamination run, as `../fixmeta/fix_meta.csv`, from the local bare clones. It was needed for a separate post-hoc direction-key check.
- **Why this has no effect.**
  - The metadata is never model input.
  - It contains no model output.
  - Its content (dates, subjects, changed files) is fixed upstream and cannot be influenced.
- **Scoring.** At scoring time, `contam_meta.csv` will be derived from it mechanically (the columns the plan requires) and frozen before `score_contam.py` runs once.
- **Owner/name mapping.** All 36 repositories were resolved from the clones' `remote.origin.url`, so the plan's "20 repositories missing an owner" issue is resolved. (The plan says 35 repositories because it counts the 222 SPEC/IMPL items; the 223 journal items include one BOTH item.)

## CD2 (2026-12-05): run location and scoring, with notes on the results (no change to the plan)
- **Runs.** The probes ran on Kaggle (OM_DEVIATIONS D3). Version 1 was cancelled by mistake and version 2 was cancelled in the queue, both before any output. Version 3 completed: 1,145/1,145 rows per coder, 7 parse failures for O1 (6 `fam`, 1 `commit_named`) and 0 for O2.
- **Freeze and scoring.** `contam_meta.csv` was derived mechanically (`derive_contam_meta.py`, 148 fixes, all with status OK). It was frozen together with the outputs in `contam_outputs_freeze.sha256` and pushed (commit 734acd1) before `score_contam.py` ran once. That run used `--coders O1 O2 --kinds O1 O2 --meta contam_meta.csv`, and its output is in `contam_score_output.txt`.
- **Two sensitivity subsets are degenerate.** This follows from model behaviour, not from a change of rule.
  - In `dir_bare`, both models answered IMPL for all 222 items. S-unguessed is therefore exactly the SPEC items.
  - O2 self-reported `remembered = yes` in 443 of 444 commit probes, yet gave no near-exact subject. S-norecall is therefore empty.
  - Both subsets are reported as INSUFFICIENT and given no interpretation.
- **H-C3 for O1 is significant but tiny.** The mean excess token F1 is 0.015 (p = 0.027), with 0 exact or near-exact subjects. The paper reads it as weak familiarity with the repositories, not recall of the fixes.
