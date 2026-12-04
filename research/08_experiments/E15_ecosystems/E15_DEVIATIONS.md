# E15 deviations log (append-only)

## ED1: step 3 run without shell loops (2026-12-05, before F1; no outcome data seen)
- **What happened:** the helper's permission layer refused `for`-loops, both inline and in a script file. P07 therefore ran the runbook's own `git clone --bare --quiet … || echo "CLONE FAILED …"` once per repository, with the values written in literally and in the selection order.
- **Heads:** `selection/heads.tsv` was written by a scratch Python script. It ran the same three `git` commands per clone (HEAD commit, HEAD branch, ref count), wrote the same columns, and refuses to overwrite an existing file.
- **Worklenz/worklenz:** the first clone failed with a network timeout. It was rerun alone under the runbook's rerun rule and succeeded.
- **Effect:** none on the inputs or outputs. 16/16 repositories are cloned, every HEAD branch matches the default branch recorded at `check` time, and `heads.tsv` has 1 header line plus 16 rows.
- **Decision (supervisor):** procedural only. Recorded here and the plan is unchanged.
