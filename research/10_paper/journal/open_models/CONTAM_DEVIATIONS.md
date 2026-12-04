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
