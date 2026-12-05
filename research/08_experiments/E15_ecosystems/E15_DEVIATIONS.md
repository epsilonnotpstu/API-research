# E15 deviations log (append-only)

## ED1: step 3 run without shell loops (2026-12-05, before F1; no outcome data seen)
- **What happened:** the helper's permission layer refused `for`-loops, both inline and in a script file. P07 therefore ran the runbook's own `git clone --bare --quiet … || echo "CLONE FAILED …"` once per repository, with the values written in literally and in the selection order.
- **Heads:** `selection/heads.tsv` was written by a scratch Python script. It ran the same three `git` commands per clone (HEAD commit, HEAD branch, ref count), wrote the same columns, and refuses to overwrite an existing file.
- **Worklenz/worklenz:** the first clone failed with a network timeout. It was rerun alone under the runbook's rerun rule and succeeded.
- **Effect:** none on the inputs or outputs. 16/16 repositories are cloned, every HEAD branch matches the default branch recorded at `check` time, and `heads.tsv` has 1 header line plus 16 rows.
- **Decision (supervisor):** procedural only. Recorded here and the plan is unchanged.

## ED2: second facet on the same operation cannot be staged (2026-12-05, during review; recorded by the supervisor)
- **What happens:** `accept` names the archived spec file by candidate and operation. A second accepted facet on the same operation in the same fix therefore collides with the first and cannot be staged.
- **Occurrence so far:** one py candidate had two facets, both SPEC. One was staged; the other is left unstaged in `key/accept_inbox/`.
- **Effect:** the choice did not depend on direction, so no direction bias. The fix cap (2) would rarely allow both facets anyway.
- **Decision:** the frozen script is not changed. Every occurrence is logged in `key/P07_LOG.md` and will be counted in the report.

## ED3: redaction in the screen view hides some logic (2026-12-05)
- **What happens:** the preview filter blanks lines containing secret-like words (token, secret, password, …). In auth or LLM code this can hide the deciding logic.
- **Rule:** the miner does not work around the filter by reading private evidence diffs. A candidate that cannot be established is rejected or deferred (TOO_LARGE_TO_ESTABLISH or NO_PARENT_MISMATCH).
- **Effect:** possible under-acceptance in auth-heavy code. This is a threat, not a bias towards either direction.

## ED4: label vocabulary for `contract_kind` and `family` set by the miner (2026-12-05)
- **What happens:** the scripts do not fix these values. P07 keeps a running vocabulary in `key/P07_LOG.md`.
- **Effect:** these fields are descriptive only. Neither the hypotheses nor the scoring depend on them.
