# RUNBOOK E15 (WP7): exact commands, in order

**Who runs what.**
- **[P07]** = the miner chat `P07_e15_miner` (claude-pstu). It uses the authenticated `gh` and `git`, and never fills a blind role.
- **[SUP]** = the supervisor: freezes, package builds and blind-role launches.
- **Blind roles** = fresh-context Claude Sonnet subagents launched by [SUP]. They never see `key/`, P07 output or transcripts, or another role's output.

**Conventions.**
- Run everything from `research/`. Python is always `/usr/bin/python3 -I -B`.
- Steps marked **[NET]** contact GitHub.
- Every output-writing step refuses to overwrite.
- **FREEZE** lines are hard gates: the next step starts only after [SUP] has written and committed that hash file.
- Only step 0 has been executed (by P04). ⚠️ marks expectations that cannot be verified offline.

Set these in every shell, [P07] and [SUP] alike:
```sh
E15=08_experiments/E15_ecosystems
export E15_UPSTREAM="/run/media/afridi/Shared Data/api_research_upstream_e15"   # NTFS, contains a space: always quote it
```
The scripts default to this same path, so `E15_UPSTREAM` only has to match.

---

## 0. [SUP] Offline tests
```sh
/usr/bin/python3 -I -B $E15/test_e15.py
```
**Expected:** `Ran 40 tests … OK`. No network, git binary, `key/` or `_external/` access.

Optional (about 2 minutes) to reproduce plan §10:
```sh
/usr/bin/python3 -I -B $E15/power_e15.py
```

## 1. [SUP] Plan freeze F0 and seed
Prerequisites:
- `$E15/prior_repos.txt` exists (supervisor-written);
- `08_experiments/.gitignore` contains `E15_ecosystems/key/`, `E15_ecosystems/selection/raw*` and `E2_labelling/e15_*/G*/`;
- you have decided on the extra patterns in plan §11: `pool_e15.json`, and the P07 transcripts (`09_collab/claude_pstu/logs/P07_*`, outside `08_experiments/`).
```sh
( cd $E15 && sha256sum E15_PLAN.md RUNBOOK_E15.md select_repos.py mine_e15.py review_e15.py build_e15.py score_e15.py test_e15.py power_e15.py prior_repos.txt > e15_plan_freeze.sha256 )
sha256sum $E15/e15_plan_freeze.sha256 | cut -c1-64 > $E15/seed_e15.txt
```
**FREEZE F0:** commit both files. From here on, any change goes through `$E15/E15_DEVIATIONS.md`.

## 2. [P07] Repository selection [NET]
```sh
( cd $E15 && sha256sum -c e15_plan_freeze.sha256 )    # every line OK, or stop and tell SUP
gh auth status                                        # must be logged in
gh api rate_limit --jq '.resources.search, .resources.core'
S="/usr/bin/python3 -I -B $E15/select_repos.py"
$S search --eco ts        # [NET] -> selection/raw/search_ts.jsonl ; prints {"ecosystem":"ts","repositories":n,"queries":6}
$S search --eco py        # [NET] -> {"ecosystem":"py",...,"queries":9}
$S screen --eco ts        # offline -> selection/seed_ts.tsv, screened_out_ts.tsv ; prints kept/screened_out
$S screen --eco py
$S check  --eco ts        # [NET] one JSON line per repo, then {"ecosystem":"ts","checked":n,"errors":e}
$S check  --eco py        # [NET]
$S select --eco ts        # offline -> selected_ts.tsv (≤ 25), excluded_ts.tsv
$S select --eco py
```
**Pacing and resuming.**
- The `Gh` wrapper paces calls: search at 2.2 s or more, core at 0.8 s or more. It backs off for 15, 60, 120, 300 and 600 s on rate-limit or server errors, and caches every response under `selection/raw/gh/`.
- **If a step is interrupted** (network, laptop sleep, usage limit), rerun the same command. Cached calls are replayed and only missing calls reach GitHub. `search` and `check` write their output file only at the end.

**Expected sizes.**
- ⚠️ A few hundred to about 2,000 repositories per ecosystem after search. `check` makes about 2 calls for a repository without a spec and up to about 18 with one, so at 0.8 s per call a large seed list takes a few hours.
- `errors` should be 0 or close to it. Report every ERROR row to SUP.
- If fewer than 25 repositories qualify in an ecosystem, all of them are selected. Report the number.

**Report to SUP:** the four counts printed by `search`/`screen`/`check`/`select` per ecosystem. **Do not open any commit content yet.**

## 3. [P07] Clone and record heads [NET]
```sh
mkdir -p "$E15_UPSTREAM"
for eco in ts py; do
  tail -n +2 "$E15/selection/selected_$eco.tsv" | cut -f1,2 | while IFS=$'\t' read -r repo clone; do
    [ -d "$E15_UPSTREAM/$clone.git" ] || git clone --bare --quiet "https://github.com/$repo.git" "$E15_UPSTREAM/$clone.git" || echo "CLONE FAILED $repo"
  done
done
printf 'clone_name\thead_sha\thead_ref\tref_count\n' > "$E15/selection/heads.tsv"
for eco in ts py; do tail -n +2 "$E15/selection/selected_$eco.tsv" | cut -f2 | while read -r clone; do d="$E15_UPSTREAM/$clone.git"
  printf '%s\t%s\t%s\t%s\n' "$clone" "$(git --git-dir="$d" rev-parse HEAD)" "$(git --git-dir="$d" symbolic-ref HEAD)" "$(git --git-dir="$d" for-each-ref | wc -l)" >> "$E15/selection/heads.tsv"
done; done
wc -l "$E15/selection/heads.tsv"      # = 1 + number of selected repositories
```
- A `CLONE FAILED` line means: rerun the loop (it skips existing clones). If a repository still fails, tell SUP; it becomes a disclosed deviation.
- Bare clones write no upstream file names, so NTFS naming limits do not apply. ⚠️ Cloning large repositories onto NTFS can be slow.
- **Never `git fetch` these clones afterwards.**

**[SUP] FREEZE F1:**
```sh
( cd $E15 && sha256sum selection/*.tsv selection/raw/search_*.jsonl selection/raw/gh/index.jsonl seed_e15.txt > e15_selection_freeze.sha256 \
  && find selection/raw/gh -type f \( -name '*.out' -o -name '*.404' \) | sort | xargs -d '\n' sha256sum | sha256sum | sed 's/-$/selection\/raw\/gh (all cached responses)/' >> e15_selection_freeze.sha256 )
```

## 4. [P07] Mining (offline)
```sh
/usr/bin/python3 -I -B $E15/mine_e15.py pool            # one inventory JSON line per repo; writes pool_e15.json, pool_e15_inventory.json, freeze_e15.json, key/pool_e15_sources.json
/usr/bin/python3 -I -B $E15/mine_e15.py nocue-sample    # writes key/nocue_sample_e15.json (60 per ecosystem if available); prints its sha256
```
**Expected.** `freeze_e15.json.counts` holds `{"ts": n, "py": m}`. ⚠️ Expect thousands per ecosystem (T50's pool3 had 12,832 candidates over 20 repositories).
- **Report to SUP:** the counts, and every repository with `known_root_paths: 0` (it contributes only behaviour-path candidates).

**[SUP] FREEZE F2:**
```sh
( cd $E15 && sha256sum pool_e15.json pool_e15_inventory.json freeze_e15.json key/pool_e15_sources.json key/nocue_sample_e15.json > e15_pool_freeze.sha256 )
```
Review must not start before this.

## 5. [P07] Review: one candidate at a time, per ecosystem
```sh
R="/usr/bin/python3 -I -B $E15/review_e15.py"         # every command first checks the F2 hashes
$R status                                             # {"ts": "next", "py": "next"}
$R next ts                                            # {"reason": "next", "candidate_id": "E15TS000…", "repo": …, "rank": 1}
$R screen E15TS000123                                 # bounded, redacted patch view (recorded in the preview ledger)
$R probe  E15TS000123 --path 'users' --pattern 'ApiProperty|status'   # parent state; add --child for the fix state
$R decide E15TS000123 NO_PARENT_MISMATCH --reason "users.controller.ts: list response unchanged; parent discrepancy unestablished."
```
- Work on one ecosystem's current candidate at a time. Alternating ecosystems is allowed, because each has its own queue; previews are ledgered globally.
- Reasons have at most 25 words.
- Reject codes are: NOT_CONTRACT_RELATED, NEW_FEATURE_OR_ENDPOINT, REFACTOR_OR_RENAME, GENERATED_OR_DOCS_ONLY_CHURN, BOTH_CHANGED_TO_NEW_BEHAVIOUR (no parent mismatch), NO_PARENT_MISMATCH, TEST_OR_CLIENT_ONLY, TOO_LARGE_TO_ESTABLISH, OTHER.

**Accept.** Write one JSON per valid operation into `$E15/key/accept_inbox/`, a private folder covered by `key/`. Then run `accept`, and run `finish` once per candidate:
```json
{"candidate_id": "E15TS000123", "operation": "GET /users/{id}", "x": "status 404 for an unknown id", "y": "return status 200 with an empty body for an unknown id",
 "direction": "IMPL", "contract_kind": "openapi_yaml", "family": "status.not_found",
 "contract": [["openapi.yaml", "/users/\\{id\\}"]], "implementation": [["src/users/users.controller.ts", "findOne"]], "route": [], "helpers": [], "confidence": 3}
```
```sh
$R accept $E15/key/accept_inbox/E15TS000123_1.json     # licence gate first (a LICENCE rejection is recorded automatically); archives the spec
$R finish E15TS000123 --reason "Parent 404 contract vs 200 handler; controller changed."
```
**`accept` and `finish` rules:**
- `direction` is SPEC, IMPL or BOTH. Use BOTH when the parent mismatch is established and the patch changes both surfaces. `finish` then records `BOTH_CHANGED_PARENT_MISMATCH`.
- For a contract-layer change in code (mode A), the `contract` locators must point at the documentation-only construct (for example `@ApiProperty`, `responses=` or `@extend_schema`) at the parent.
- `finish` applies the fix cap (2), the repo cap (10, with BOTH counted) and the BOTH package cap (25 per ecosystem).

**Stopping (plan §9).**
- `next ECO` returns `target` (60 SPEC+IMPL items), `budget` (1,500 decisions and the round completed), `exhausted` or `stopped`.
- At `budget`, record the stop:
```sh
$R stop ts --reason "Review budget of 1500 decisions reached after a complete round."
```

**No-cue audit**, after both ecosystems have stopped. Repeat until `nocue-next` prints `None`:
```sh
$R nocue-next                                         # index n
$R nocue-screen n
$R nocue-decide n NOT_CONTRACT_RELATED --reason "…"   # or MISMATCH_RESOLVING_SPEC|MISMATCH_RESOLVING_IMPL|MISMATCH_RESOLVING_BOTH, or any reject code
```

**Report:**
```sh
$R report                                             # writes summary_e15.json and yield_e15.csv; prints the funnel per ecosystem
```
**Report to SUP:** the funnel only (counts). Do not quote item contents or directions in the handover message.

**[SUP] FREEZE F3:**
```sh
( cd $E15 && find key/e15_decisions key/e15_items key/e15_capped key/e15_licences key/e15_previews key/e15_accept_specs key/e15_nocue_decisions key/e15_stops -type f 2>/dev/null | sort | xargs -d '\n' sha256sum > e15_review_freeze.sha256 && sha256sum summary_e15.json yield_e15.csv >> e15_review_freeze.sha256 )
```

## 6. [SUP] Item package
Run this on the machine that holds the earlier rounds: `build.py` lists the earlier upstream folders and reads the auth fixtures of the earlier rounds.
```sh
/usr/bin/python3 -I -B $E15/build_e15.py --stage items     # E2_labelling/e15_blind + key/e15_key.csv, e15_accepted_full.json, e15_build_log.json, e15_shuffle_salt.txt
/usr/bin/python3 -I -B $E15/build_e15.py --stage verify    # {"verified": true, "items": …}
head -1 08_experiments/E2_labelling/e15_blind/items.csv     # item_id,repo,operation   (NO proposition column)
( cd 08_experiments/E2_labelling && find e15_blind -type f | sort | xargs -d '\n' sha256sum > ../E15_ecosystems/e15_packages_freeze.sha256 )
```
⚠️ `build.py:prepare` may refuse an item, for example on an ambiguous YAML projection or a missing locator. If it does, ask P07 for a corrected item record, disclose the correction in `E15_DEVIATIONS.md`, and never edit the package by hand.

**FREEZE F4.**

## 7. [SUP] Blind roles (fresh-context Claude Sonnet subagents)
**Launch template.** One subagent per package directory; it has never seen keys, P07 output or another role's output:
> You are role `<ROLE>` (`<W4|J5|J6|K9|K10>`). Your working directory is `08_experiments/E2_labelling/<package>/`. Read `<TASK file>` there and follow it exactly. You may read only files inside this directory and `09_collab/PROTOCOL.md`. Do not open any other directory, any `key/` path, any `09_collab/claude_pstu/logs/` file, or any file named `codes_*`, `match_*` or `props_*` other than the one you write. Write `<output file>` in this directory and finish with a 3-line summary.

**Step 1. Writer.**
```sh
/usr/bin/python3 -I -B $E15/build_e15.py --stage write     # "write packages N" ; e15_write_b1..bN
```
Launch W4 once per `e15_write_b*` (task `TASK_WRITE.md`, output `props_W4.csv`). Then:
```sh
( cd 08_experiments/E2_labelling && sha256sum e15_write_b*/props_W4.csv > ../E15_ecosystems/e15_writer_freeze.sha256 )
```
**FREEZE F5.**

**Step 2. Matchers.**
```sh
/usr/bin/python3 -I -B $E15/build_e15.py --stage match     # e15_match/pairs.csv
```
Launch J5 and J6 independently on `e15_match` (task `TASK_MATCH.md`, outputs `match_J5.csv` and `match_J6.csv`).

**Step 3. Coders.**
```sh
/usr/bin/python3 -I -B $E15/build_e15.py --stage code      # e15_code_b1..bN (W4 propositions; NONE dropped)
```
Launch K9 and K10 independently in each `e15_code_b*` (task `TASK_CODE.md`, outputs `codes_K9.csv` and `codes_K10.csv`).

**Step 4. Boundary audit** (as in E14). Grep every subagent transcript:
```sh
grep -nE 'E15_ecosystems/key|/key/|claude_pstu/logs|accepted_full|e15_key|pairs\.csv' <coder and writer transcripts>   # expect no hits
grep -nE 'codes_K(9|10)\.csv|match_J(5|6)\.csv' <transcripts of the other role>                                     # only the role's own file
```
Then hash the outputs:
```sh
( cd 08_experiments/E2_labelling && sha256sum e15_match/match_J5.csv e15_match/match_J6.csv e15_code_b*/codes_K9.csv e15_code_b*/codes_K10.csv > ../E15_ecosystems/e15_outputs_freeze.sha256 )
```
**FREEZE F6.**

## 8. [SUP] Score once
```sh
( cd $E15 && sha256sum -c e15_plan_freeze.sha256 && sha256sum -c e15_outputs_freeze.sha256 )   # all OK
/usr/bin/python3 -I -B $E15/score_e15.py --out $E15/e15_scores.csv | tee $E15/e15_score_output.txt
```
**Expected:** the H-E15-2 line; H-E15-1 with sensitivities (a–c); secondary verdicts per ecosystem and contract mode; the descriptives; and `second-family re-coding: not run`. Then write `E15_RESULTS.md` (post-hoc material clearly marked).

## 9. [SUP] Optional, after F6: second-family re-coding (descriptive)
```sh
/usr/bin/python3 -I -B $E15/build_e15.py --stage recode    # e15_recode_b1..bN: fresh copies, no K9/K10 files
```
Run K11 and K12 (Codex after 2026-12-29, or an open-weight model), same task, outputs `codes_K11.csv` and `codes_K12.csv`. Hash them into `e15_recode_freeze.sha256`, then rerun the scorer:
```sh
/usr/bin/python3 -I -B $E15/score_e15.py --out $E15/e15_scores_recode.csv | tee $E15/e15_score_output_recode.txt
``` The primary verdicts must be unchanged; the re-coding lines are descriptive only.
