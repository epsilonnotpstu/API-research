# E14 results: direction-blind, cue-free propositions on E10, E12 and E13 (journal WP2)

**Status.**
- Scored once on 2026-12-03 with the frozen scorer (`e14_plan_freeze.sha256` verified OK).
- Outputs were frozen before scoring (`e14_outputs_freeze.sha256`).
- Raw scorer output: `e14_score_output.txt`; table: `e14_scores.csv`.
- Post-hoc checks are in `e14_posthoc_output.txt` and are marked as such.

## Runs
- **Writer W3:** 10 batches, 137 items. NONE for 5 items, leaving 132 propositions.
- **Matchers J3 and J4:** 137 pairs each.
- **Coders K7 and K8:** 10 batches each, 132 items.
- **Who ran the roles:** every role was a fresh-context Claude Sonnet subagent confined to one package directory. Agent ids are in `e14_runs.txt`. Codex was unavailable (limitation; see the plan).
- **Boundary audit** (mechanical grep of all 20 coder transcripts):
  - No coder opened the other coder's codes file or report.
  - No coder opened a key file or the earlier blind codes.
- **Incidents** (none affects a code):
  - **K8 b4 and K8 b5:** `ls` listings of the shared package showed the file *names* `codes_K7.csv` and `codes_report_K7.md`. The files were not opened.
  - **K8 b5:** a scratch-script name collided with another process's file. The script was rebuilt in its own work directory.
  - **K8 b3:** one `diff` was run with a wrong relative path to a sibling item. The path did not exist, so nothing was read.
  - **K8 b7:** one `cmp` compared the same source file across two items in its own batch (byte-identical). The result was not used for coding.

## Pre-registered results
| Measure | Result |
|---|---|
| Writer NONE | 5 / 137 |
| J3 match | SAME 75, PARTIAL 3, DIFFERENT 54, NONE 5 |
| J4 match | SAME 73, PARTIAL 2, DIFFERENT 57, NONE 5 |
| J3–J4 κ | 0.960 |
| K7–K8 κ | 0.981 |
| Final kinds (132 coded) | DELIBERATE 95, ACCIDENTAL 35, UNCLEAR 2 |
| **H-E14-2** banned-cue share | 5/132 = 3.8% → **PASS** (≤ 10%) |
| **H-E14-1** (J3 = SAME) | P(SPEC \| DELIBERATE) 37/48 = 0.77 vs P(SPEC \| ACCIDENTAL) 3/26 = 0.12; Fisher one-sided p = 4.4e-08; cluster-bootstrap RD 95% [0.37, 0.87] → **PASS** |
| Sensitivity (a): J3 ∈ {SAME, PARTIAL} | 40/51 vs 3/26; p = 1.6e-08; RD [0.39, 0.87] → PASS |
| Sensitivity (b): J3 = J4 = SAME | 35/46 vs 3/26; p = 9.1e-08; RD [0.36, 0.86] → PASS |
| Sensitivity (c): cue-free propositions only | 37/48 vs 3/26 (no SAME item carried a cue) → PASS |
| Per sample: e13 | 24/30 vs 0/10; p = 9.5e-06; RD [0.53, 1.00] → PASS |
| Per sample: e10 | 7/12 vs 0/2 → INSUFFICIENT (arm < 8) |
| Per sample: e12 | 6/6 vs 3/14 → INSUFFICIENT (arm < 8) |
| E14 kinds vs original GPT kinds (SAME items) | 69/74 agree; κ 0.850 |
| Original-miner propositions with a cue (same SAME items) | 26/75 |

In the per-sample rows, e10 and e12 are underpowered alone but point the same way.

## Post-hoc checks (not pre-registered)
- **Selection by the SAME filter.**
  - Truth SPEC: 40/75 SAME (53%). Truth IMPL: 35/62 SAME (56%).
  - The matcher filter therefore does not select by direction.
- **All coded items, any match:** 62/95 vs 9/35; Fisher p = 5.9e-05.
- **Negative control: J3 = DIFFERENT only.**
  - Here the blind writer described a *different* divergence from the one the fix repaired.
  - Result: 22/44 vs 6/9, p = 0.90, so no association.
  - This is what we expect if kind predicts the direction of *the repaired divergence itself*, and not some repository-level or wording artefact.

## Interpretation
- The kind → direction association survives direction-blind, cue-free authoring on the three later confirmatory samples (E10, E12, E13).
- Together with E8b (E7, T47), every confirmatory sample is now covered by a direction-blind proposition author.
- The κ of 0.85 between the new kinds and the original GPT kinds shows that the original kinds were not artefacts of the miner's causal wording. This answers the leakage objection (Reviews 1 and 2, objection B).
- **Limitations:**
  - All E14 roles come from one model family (Claude Sonnet).
  - The SAME rate (55%) means that for almost half the items, a blind reader of the parent state identifies a different divergence first. The journal paper should report this as a property of the elicitation step.
