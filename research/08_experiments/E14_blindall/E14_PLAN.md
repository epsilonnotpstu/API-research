# E14: direction-blind, cue-free propositions for all later confirmatory samples (journal WP2): pre-registration

**Status.** Pre-registered by Claude (supervisor-delegated) on 2026-12-03, before any E14 run. Hashes are in `e14_plan_freeze.sha256`. Scoring happens once, after the outputs are frozen (`e14_outputs_freeze.sha256`).

## Why
Two journal reviews (`10_paper/journal/REVIEW_1_claude.md`, `REVIEW_2_independent.md`) flag **leakage**. In E10, E12 and E13 the kind was coded from propositions written by a miner who knew the repair direction. E8/E8b removed that author only for the E7 and T47 items. A post-hoc check (`10_paper/journal/analysis/leakage_check_output.txt`) found two patterns:
- causal and omission vocabulary appears in 59% of ACCIDENTAL propositions, against 23% of DELIBERATE ones;
- it appears in 48% of IMPL-direction propositions, against 27% of SPEC-direction ones.

E14 repeats the E8 design on all E10, E12 and E13 items, with a stricter wording rule: **observable behaviour only, no causal or omission vocabulary**.

## Items and materials
- **Items.** All E10 (V), E12 (U) and E13 (Q) items with set = new, 137 in total, with the same ids and the same parent-state `contract/` and `impl/` files as `e10_blind`, `e12_blind` and `e13_blind`.
- **Truth.** `E7_mining/key/e10_key.csv`, `e12_key.csv` and `e13_key.csv`. Only items whose truth is SPEC or IMPL enter the analysis.
- **Supervisor.** Claude has opened the keys, so it makes no item-level judgement.
- **Role holders.** Every role is a **fresh-context Claude Sonnet subagent**, confined to one package directory. Codex is unavailable until 2026-12-29, so all roles come from one model family. This is a documented limitation.

## Steps
1. **Writer W3.** Packages `E2_labelling/e14_write_b1`–`b10`, about 14 items each. Each package holds `items.csv` (item_id, repo, operation) and the files. The task is `TASK_WRITE_E14.md`.
   - **Content.** E8's task, with an extended wording rule. Y must describe only the externally observable behaviour of the implementation: what it returns, accepts, rejects, sets or serialises.
   - **Additionally banned words:** omit*, never, missing, lack*, ignor*, forg*, fail*/fails to, without, unhandled, does not handle/check/set/map/validate/read, no mapping/handler/check/validation, null, exception, crash*, error-prone, oversight, cause, because, since.
   - **Exception.** Literal status codes and media types, such as "500" or "returns status 500", are allowed.
2. **Matchers J3 and J4.** Package `E2_labelling/e14_match`, task `TASK_MATCH.md` from E8b, verbatim.
   - Each matcher sees `pairs.csv` with A = the miner's original proposition and B = W3's proposition.
   - J3 and J4 work independently.
3. **Coders K7 and K8.** Packages `E2_labelling/e14_code_b1`–`b10`.
   - Each package holds `items.csv` (item_id, repo, operation, **W3's proposition**) and the files.
   - The task is `TASK_CODE.md` from `e13_blind`, verbatim. Items where W3 wrote NONE are not coded.

## Final codes
- **Match.** Primary = J3. Sensitivity: J3 = J4 = SAME.
- **divergence_kind.** K7 = K8 gives that value; if they differ, the code is UNCLEAR. UNCLEAR is excluded from the 2 × 2 tables and reported.

## Hypotheses (α = 0.05)
- **H-E14-1 (primary).**
  - Population: truth SPEC or IMPL, and J3 = SAME.
  - Claim: P(SPEC | DELIBERATE) > P(SPEC | ACCIDENTAL).
  - PASS requires all of:
    - a one-sided Fisher exact test p < 0.05;
    - a repository-cluster bootstrap 95% CI of the risk difference that excludes 0 (2,000 resamples, seed 1);
    - both arms with at least 8 items. Otherwise the verdict is INSUFFICIENT.
- **H-E14-2 (wording compliance).** At most 10% of W3's non-NONE propositions contain a banned cue, by the mechanical regex in `score_e14.py`. This is reported; if it fails, the primary analysis is repeated on cue-free propositions only, as a sensitivity analysis.
- **Descriptive:**
  - the counts of NONE, SAME, PARTIAL and DIFFERENT;
  - J3–J4 κ and K7–K8 κ;
  - κ between E14 final kinds and the original GPT final kinds on SAME items;
  - the per-sample tables;
  - the sensitivity analyses: (a) J3 ∈ {SAME, PARTIAL}; (b) J3 = J4 = SAME; (c) cue-free propositions only.

## Interpretation
- **PASS.** The kind → direction association survives direction-blind, cue-free authoring on the later samples. Together with E8b, every confirmatory sample is then covered.
- **FAIL (both arms ≥ 8).** The later-sample associations depended on the miner's wording. The paper must then restrict its claim accordingly.
