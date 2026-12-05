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

## ED5: `finish` crashed when an accept brought the repository to REPO_CAP; script patched (2026-12-05, during review)
- **What happened:** `finish E15PY000929` wrote its 2 kept items, then called `decide(_final=True)`. `decide` calls `evidence`, which calls `require_current`. With the new items counted, the repository had reached REPO_CAP (10), so `next_candidate` skipped this candidate and the assertion "Candidate is not the one under final decision" fired. The result was a half-finished transaction: items written, no decision.
- **Patch:** a pure reorder. `finish` now records the decision **before** writing the items, and no logic changed.
  - `review_e15.py` sha256 changed from `fd6e3366…0ce53` (as frozen in F0, `e15_plan_freeze.sha256`) to `9eb8a784…f8fb8`.
  - `test_e15.py` passes 40/40.
- **Rollback:** the 2 item files written by the crashed call (`N15_E15PY000929_3147f3914a71.json` and `N15_E15PY000929_5c765fbace3d.json`) were moved, unchanged, to `key/ed5_rolled_back/`. The staged operations in `key/e15_valid/E15PY000929/` were kept. The candidate is current again and is finished with the patched script.
- **Effect on earlier decisions:** none. The bug can only fire on the candidate that fills a repository, and this was the first time that happened (`status` returned `next` for both ecosystems throughout).

## ED6: staging fewer than all valid operations (2026-12-05; extent to be confirmed by P07)
- **The rule:** runbook §5 says to stage one JSON per **valid** operation, and plan §5 says caps drop operations "in byte order of the operation string (direction is never read)".
- **What happened:** on E15PY000929 the miner staged only the first 2 valid facets in diff order and left a third, of the other direction, unstaged. This pre-empted the script's byte-order selection.
- **Correction:**
  - For E15PY000929, the third facet is staged before `finish`, so the frozen byte-order rule makes the choice.
  - For earlier candidates, P07 reports every finished candidate where more valid operations existed than were staged. The count goes in the E15 report as a disclosed deviation. Finished candidates are not unwound.
- **ED5 detail:** the repository that reached REPO_CAP was spoo-me/spoo (via E15PY000929). The patched `finish` kept 2 operations and capped 0.
- **ED6 audit result (P07, turn 9):** no finished candidate left a valid operation unstaged.
  - The only extra facets were the 2 same-operation collisions already recorded under ED2: E15TS000429 and E15PY000113.
  - E15TS000015 staged 3 operations, and the script capped 1 (FIX_CAP), as intended.
  - On E15PY000929, the third facet turned out not to be a valid parent mismatch: its route is excluded from the schema, and part of it is redacted. ED6 therefore had no effect on any item.

### Note (2026-12-05, supervisor): E15TS001319 duplicates E15TS001077
- E15TS001319 (rank 107) has the same patch as E15TS001077 (rank 88): both have `patch_sha256` 12b5d683…, 13 lines, in the same repository (kanbn/kan).
- E15TS001077 was accepted in turn 13. In turn 14, E15TS001319 was decided as NO_PARENT_MISMATCH instead of being coded like its first copy, as the duplicate rule requires. P07 flagged the inconsistency itself.
- **Effect on items: none.** A duplicate cannot add an item, because of the dedupe ruling. Decisions are append-only, so the record is not changed.
- In the reason-code counts of the review report, this decision will be listed as a duplicate of E15TS001077.
- Before deciding any candidate, the miner must now check whether its `patch_sha256` matches a candidate that has already been decided.

### Note (2026-12-05, supervisor, at F3): plan-freeze check after ED5
- `sha256sum -c e15_plan_freeze.sha256` reports exactly one failure: `review_e15.py`. This is the ED5 patch, and the current hash is the 9eb8a784… recorded in ED5.
- F0 is left unchanged. The patched hash is recorded in `e15_plan_freeze_ed5_addendum.sha256`.
- The scoring gate in RUNBOOK §8 is applied as follows:
  - every F0 entry must be OK except `review_e15.py`;
  - `review_e15.py` must be OK against the addendum.

## ED7 (2026-12-05, supervisor, before any package existed): exact-path precedence in the JSON contract projection
- **What happened.** `build_e15.py --stage items` refused E15TS000311 with "Cannot identify operation in large JSON contract".
  - The inherited `E7_mining/build.py:project_json` selects path keys with `target == p or target.endswith(p)`.
  - For `GET /queues/{name}/jobs`, both `/queues/{name}/jobs` and `/jobs` qualify, so the requirement of a single candidate fails. The item record is correct; the matching rule is too loose.
- **Change.** `build_e15.py` gets an adapter in the same way as the existing `project_yaml` adapter. When the operation's path is an exact key of `paths`, the adapter passes exactly that key's pointers (`/paths/<p>/<method>`, plus `/paths/<p>/parameters` if present). These are the pointers the default branch copies. Otherwise the original function runs unchanged.
  - Every item that already built gets the same excerpt, because its single candidate was the exact key or was found by the unchanged branch.
  - `test_e15.py` passes 40/40.
  - The `build_e15.py` hash is appended to `e15_plan_freeze_ed5_addendum.sha256`.
- **Timing.** No package, writer, matcher or coder output existed. The items stage writes nothing until it succeeds, apart from the random shuffle salt, which is not related to any outcome.
- **The other three refusals are handled by P07 with corrected item records, as the runbook requires.**
  - E15PY000545: a forbidden legacy word in the miner proposition.
  - E15TS000439: the operation path does not match the contract key at the parent.
  - E15TS000921: the privacy scan.
  - Each correction is disclosed below as P07 reports it.

### ED7 resolution (2026-12-05): corrections applied, packages built (F4)
- P07's corrected records are in `key/e15_items_corrections/`.
  - **E15PY000545: corrected.** Only "a fixed default" was changed to "a constant default" in the proposition; the meaning is the same.
  - **E15TS000439: withdrawn.** The divergence is exactly that the documented path lacks `{phone}`, so the projection cannot select it.
  - **E15TS000921: withdrawn.** The projected contract excerpt itself trips the privacy scan (category `structured_private_value`), and no record field can avoid it.
- **How the corrections were applied.** The three original records were moved, unchanged, to `key/e15_items_superseded/`, and the corrected E15PY000545 was placed in `key/e15_items/`. Hashes of all three folders are in `e15_review_freeze_corrections.sha256`, an addendum to F3.
- **Result.** 64 items in total: ts 32 (34 − 2 withdrawn; both are wppconnect items) and py 32. `build_e15.py --stage items` and `--stage verify` succeeded (verified true, 313 files), and F4 is in `e15_packages_freeze.sha256`.
- **Timing.** No blind role had started.

### Note (2026-12-05, supervisor, at F6): blind roles completed; matcher J5 rationales
- **Roles.** All blind roles ran as fresh-context Claude Sonnet subagents, launched with the RUNBOOK §7 template:
  - W4: 5 batches, 64 items, 5 NONE;
  - J5 and J6: independent of each other;
  - K9 and K10: 5 batches each, 59 items.
- **Boundary audit.** The audit looked at tool-call inputs only, because the launch prompts themselves name the forbidden paths. No role touched `key/`, P07 logs, `accepted_full`, `e15_key` or `pairs.csv` (coders); another role's file; or the other matcher's or coder's file.
  - The only path outside an agent's own directory was one failed `cd` by a writer into a directory that does not exist (`08_experiments/E5_dummy`). Nothing was read through it.
- **Matcher J5 rationales.** J5 wrote one generic rationale per category, not one per item. Its labels agree with J6's on 62/64 items; the two disagreements are G008 (DIFFERENT vs PARTIAL) and G030 (PARTIAL vs DIFFERENT).
  - J5 was not re-run. A re-run chosen after seeing outputs would be a selection step, and the rationale column is not scored.
  - This is disclosed as a quality limitation of J5.
- **G060.** W4's proposition for G060 quotes the literal error message "Failed to update card". It is left as written, and H-E15-2 counts it mechanically.
- **F6.** The hashes are in `e15_outputs_freeze.sha256`.
