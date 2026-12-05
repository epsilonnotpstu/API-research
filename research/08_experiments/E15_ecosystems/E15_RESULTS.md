# E15 results: new ecosystems (TypeScript Express/NestJS, Python FastAPI)

The scorer was run once on 2026-12-05, after F6 (`e15_outputs_freeze.sha256`). The gate checked `e15_plan_freeze.sha256` with the ED5/ED7 addendum. Output: `e15_score_output.txt`; per-item scores: `e15_scores.csv`.

## Corpus
- **Repositories.** 16 repositories were selected mechanically (F1).
- **Review.** ts reached its budget stop at 1,500 decisions. py's pool was exhausted at 1,393 decisions. Both are in F3, with the corrections addendum.
- **Items.** 66 items were accepted, and 64 were packaged after 2 withdrawals (ED7 resolution).
  - Truth: SPEC 35, IMPL 27, BOTH 2. By ecosystem: ts 32, py 32. By contract mode: A 35, D 29.
- **No-cue audit (descriptive).** Of the 120 cue-free random commits, 1 resolved a mismatch (py, SPEC). The cue filter therefore misses few mismatch-repairing commits.

## Blind pipeline
- **W4.** Wrote propositions for 59 items and NONE for 5.
- **Matchers.**
  - J5: SAME 40, PARTIAL 6, DIFFERENT 13, NONE 5.
  - J6 has the same counts; κ = 0.944.
- **Coders.** K9 vs K10 κ = 0.922. Final kinds: DELIBERATE 39, ACCIDENTAL 18, UNCLEAR 2.

## Confirmatory
- **H-E15-2 (wording compliance): PASS.** 1/59 propositions (0.017) match the banned-cue regex.
- **H-E15-1 (kind × direction, J5 = SAME): PASS.** 20/24 vs 0/12. One-sided Fisher p = 1.45 × 10⁻⁶; cluster-bootstrap RD 95% [0.588, 1.000].
- **Sensitivities: all PASS.**
  - (a) SAME or PARTIAL: 23/29 vs 0/13 (p = 1.06 × 10⁻⁶).
  - (b) J5 = J6 = SAME: identical to the primary.
  - (c) cue-free propositions: identical to the primary.
- **Leave-one-repository-out.** The largest p is 5 × 10⁻⁵ (without wppconnect-server).

## Secondary (not confirmatory)
Every per-ecosystem and per-mode test is **INSUFFICIENT**, because one arm has fewer than 8 items. The descriptive counts point the same way:

| Subset | DELIBERATE: SPEC | ACCIDENTAL: SPEC |
|---|---|---|
| py | 12/15 | 0/7 |
| ts | 8/9 | 0/5 |
| mode A | 15/17 | 0/3 |
| mode D | 5/7 | 0/9 |

## Descriptive
- **Writer recall by truth (J5 = SAME).** SPEC 22/34, IMPL 16/23, BOTH 2/2.
- **Kinds among IMPL items.** ACCIDENTAL 14, DELIBERATE 9. This includes items where the writer described a different discrepancy.
- **Negative control (J5 = DIFFERENT).** 7/10 vs 2/3, INSUFFICIENT.
- **Second-family re-coding.** Not run (RUNBOOK §9 is optional).

## Caveats
- The target was about 120 items, and 64 were obtained. The confirmatory test still passes, but the per-ecosystem tests are underpowered.
- Every role is Claude-family:
  - the miner: Opus, via claude-pstu;
  - the writer, matchers and coders: Sonnet.
  
  So the "second model family" protection used in S1–S5 is absent here.
- The miner, P07, knew the directions, as in every earlier sample. The writer, matchers and coders were blind (boundary audit clean).
- See also E15_DEVIATIONS ED1–ED7 and the F3/F6 notes. The J5 rationales are generic.
