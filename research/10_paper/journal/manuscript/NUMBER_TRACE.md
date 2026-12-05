# NUMBER_TRACE: numeric claims in `R1_emse.md` → source

Paths are relative to `research/`. Abbreviations:

| Abbrev. | File |
|---|---|
| DRAFT | `10_paper/R1_draft.md` |
| RA | `10_paper/journal/analysis/reanalysis_output.txt` |
| LC | `10_paper/journal/analysis/leakage_check_output.txt` (regex in `leakage_check.py` l.7–8) |
| SEL | `10_paper/journal/analysis/selection_output.txt` |
| DI | `10_paper/journal/manuscript/describe_items_output.txt` (from `describe_items.py`, post hoc, descriptive; written for this manuscript) |
| E14S / E14R / E14P / E14PLAN | `08_experiments/E14_blindall/e14_score_output.txt` / `E14_RESULTS.md` / `e14_posthoc_output.txt` / `E14_PLAN.md` |
| E4R, E6R, E7R, E8R, E9R, E10R, E11R, E12R, E13R | `08_experiments/E*/E*_RESULTS.md` |
| E7S | `08_experiments/E7_repairdir/e7_scores.csv` (row `primary`) |
| SPECX | `08_experiments/X_specificity/specificity_explore_output.txt` |
| PILOT / NOISE | `08_experiments/E1_pilot/pilot_results/PILOT_SUMMARY.md` / `NOISE_FLOOR_SPEC.md` |
| HVP / OMP | `10_paper/journal/human_validation/HV_PLAN.md` / `10_paper/journal/open_models/OM_PLAN.md` |
| PLANS | `08_experiments/E8_blindprop/E8_PLAN.md` l.46, `E8_PLAN_AMENDMENTS.md` l.22, `E9_PLAN.md` l.56, `E10_PLAN.md` l.50–70, `E11_PLAN.md` l.48, `E12_PLAN.md` l.42–57, `E13_PLAN.md` l.33–47 |

"Derived" = simple arithmetic on the cited counts (shown).

## Abstract

| Claim | Source |
|---|---|
| 223 items, 149 fixes, 36 repositories, five samples | RA l.1; DI (1) ALL |
| 118 of 145 vs 6 of 74 | RA l.11 |
| RE OR 40.3 [14.9, 109.4], I² 0% | RA l.9 |
| RD 0.73 [0.62, 0.83] | RA l.11–12 (0.733; [0.618, 0.833]) |
| 37/48 vs 3/26 | E14S l.5; E14R table |

## §1 Introduction

| Claim | Source |
|---|---|
| 15 days, 13 industrial APIs, 63% of failures, 50% of faults | DRAFT l.58 ([P001]) — ⚠️ not verified against P001 itself (AUDIT_P03 #9); supervisor to check |
| >1,000 public specifications | DRAFT l.59 ([P004]) — ⚠️ not verified against P004 itself (AUDIT_P03 #9) |
| 248 items, 174 fixes, 40 repositories | DRAFT l.10, l.39 |
| 223 confirmatory items, five disjoint samples | RA l.1 |

## §2 Background

| Claim | Source |
|---|---|
| rationale ≤ 40 words | DRAFT l.180 |
| Running example propositions (X04 cwms-data-api, X13 basyx), years 1800/3000 | `10_paper/journal/analysis/items.csv` rows X04, X13 (miner-written text; kinds and directions in same rows) |

## §4 Study design

| Claim | Source |
|---|---|
| Figure 1: S1 45 items/15 repos, S2 41/8, S3 40, S4 36, S5 61 / 15 of 20 repos; 222 items OM; 120 items HV | DI (1); E13R "Sample"; OMP; HVP |
| ≥ 300 commits; 20 repositories | DRAFT l.137, l.339 |
| ≤ 8 implementation files | DRAFT l.142 |
| caps 6 / 10 per repo, 2 per fix | DRAFT l.133–136 |
| confidence 1–3 | SEL l.11–12 (conf levels); `E6_realfix/README.md` l.13 |
| Table 1 all columns (items, directions, clusters, repos, GPT kinds per sample and total 223, 124/98/1, 149, 36, 145/74/4) | DI (1) |
| 25 Phase I items; corpus 248/174/40 | E7R "Data" (25 exploratory); DRAFT l.10 |
| 93 of 149 clusters singletons; largest 9; 14 of 36 repos at 10; median 5 | DI (2), (3) |
| 68 code-first, 155 design-first | DI (4) MERGED lines |
| gpt-6.1-sol, high effort; Claude Sonnet | E8R "Runs"; E11R "Runs"; E14R "Runs" |
| one-line scorer fix (CSV field-size limit) | E12R "D1" |
| BOTH item kind UNCLEAR; no table change | RA l.25–28 |
| Minimum arm sizes 8 (S1, blind I, S3, blind II), 5 (S4, S5, cross-family), 10 (HV, OM) | DRAFT l.191 (S1); PLANS; E14PLAN "H-E14-1"; HVP H-HV-2; OMP H-OM-1 |
| bootstrap 5,000 replicates, seed 20261203 | `reanalysis.py` docstring l.5 and `boot()` l.47 |

## §5 RQ1

| Claim | Source |
|---|---|
| 4 SUTs; 5–49 operations | PILOT §1 table |
| Schemathesis 3.39.16; 300 s; max 100 examples; seeds 1–3 | PILOT §1 |
| EvoMaster 6.2.0 black-box | PILOT §5 H9 ("EvoMaster v6.2.0") |
| Noise-floor rule (NEW on mutated op > max NEW over baseline replicates) | NOISE "নিয়ম" |
| 34 of 61; REQUEST_LOOSE 6 of 25 | PILOT §5 H1; DRAFT l.203 |
| 12 code mutants; 25 of 31 paired-seed runs | PILOT §5 H7 update |
| EvoMaster 20/26, Schemathesis 19/26 | PILOT §5 H9 |
| 161 baseline violations; κ 0.73 | PILOT §4 |
| 30 of 112 (27%) BOTH | PILOT §5 H2 |
| 26 of 161 (16%) TEST | PILOT §5 H6 |

## §6 RQ2

| Claim | Source |
|---|---|
| Phase I 11/15 vs 0/10 | E7R table, "Exploratory (25 E6 items)" |
| Table 3 counts and Haldane ORs, all five samples | RA l.4–8 |
| S1 p = 4 × 10⁻⁶ | E7S row `primary` (p column `4e-06`) |
| S2 p = 4.9 × 10⁻⁷ | E9R "Kind → direction on new data" |
| S3 p = 2.7 × 10⁻⁴; clusters 7/11 vs 1/9, p = 0.025 | E10R "Pre-registered tests"; "Exploratory" item 3 |
| S4 p = 1.3 × 10⁻⁷; clusters 11/11 vs 2/13, p = 3.1 × 10⁻⁵ | E12R H-E12-1 |
| S5 p = 2.2 × 10⁻⁷; clusters 22/29 vs 1/13, p = 4.7 × 10⁻⁵ | E13R H-E13-1 |
| Pooled 118/145 = 0.81, 6/74 = 0.08 | RA l.11; derived 118/145 = 0.814, 6/74 = 0.081 |
| S1 sensitivities 12/16 vs 0/5; 19/24 vs 0/10; popularity 12/16 vs 0/6, 14/17 vs 0/5 | E7R H-E7-1 table and "Further checks" |
| LOO max p 6.7 × 10⁻⁵ (S1), 8.7 × 10⁻⁶ (S5) | E7R "Robustness"; E13R "Leave-one-repository-out" |
| Table 4 GPT row (40.3 [14.9, 109.4]; τ² 0.000; I² 0%; Q 2.67; MH 83.4; 118/145 vs 6/74; RD 0.733; [0.618, 0.833]; OR [18.9, 204.8]) | RA l.9–12 |
| Table 4 Claude row (98.2 [29.4, 327.9]; 0.000; 0%; 2.22; 346.8; 118/138 vs 2/74; 0.828; [0.732, 0.906]; [60.6, 1153.7]) | RA l.20–23 |
| Figure 2 Claude per-sample ORs 81.3, 208.1, 34.3, 385.0, 196.4 | RA l.15–19 |
| "about 0.81" / "about 0.08" / "between 0.62 and 0.83" | derived from RA l.11–12 |
| ACCIDENTAL → IMPL 68/74 = 0.92 | derived: 74 − 6 = 68 (RA l.11) |
| S3–S5 44/50 = 0.88 [0.76, 0.94] | E13R "Pooled … Rule precision" |
| DELIBERATE → SPEC 118/145 = 0.81; S5 33/43 = 0.77 [0.62, 0.87] | RA l.11; E13R "Rule precision" |
| 6 items / 4 clusters / 3 samples; 27 items / 21 clusters | DI (5) (sum of per-sample lines: 0+0+2+3+1 items, 0+0+1+2+1 clusters; 7+5+5+0+10 items, 6+4+4+0+7 clusters) |
| Specificity S1 15/18 vs 11/26, p = 0.007 | E7R H-E7-2 |
| S3–S5 37/43 vs 36/79, p = 7.6 × 10⁻⁶; within deliberate 37/40 vs 30/39, p = 0.052 | SPECX l.16–17 |
| significant in S3 and S4, not S5, reversed with Claude in S4 | SPECX l.2, l.5, l.8, l.11 |

## §7 RQ3

| Claim | Source |
|---|---|
| Proposition-only 44/44, κ 1.000; 26/33 vs 0/11 | E7R "Proposition-only control" |
| specificity κ 0.371; GENERIC 5/6 vs SPECIFIC 21/38, p = 0.20 | E7R same table |
| Cue in 44/74 ACCID (59%), 33/145 DELIB (23%) | LC l.1 (percentages derived) |
| Cue in IMPL 47/98 (48%), SPEC 33/124 (27%) | LC l.7 (IMPL True 47 + False 51 = 98; SPEC True 33 + False 91 = 124) |
| 142 without cue: 88/112 vs 3/30, OR 28.4 [8.6, 94.1] | LC l.2 (142 = 112 + 30, derived) |
| Claude no-cue 87/106 vs 2/30, OR 51.2 [12.8, 203.9] | LC l.5 |
| Blind I: 35 SAME unchanged; 22/29 vs 0/6, p = 0.0011; minimum 8 | E8R H-E8-1 table; "Descriptive" item 1 |
| Pooled 39/48 = 0.81 [0.68, 0.90] vs 0/10 [0.00, 0.28], OR 87.3 [4.7, 1626], p = 1.8 × 10⁻⁶ | E8R "H-E8-1, pooled" |
| 43/54 vs 0/11; 47/68 vs 1/12, p = 0.0001 | E8R pooled table |
| 37/46 vs 0/10, p = 2.6 × 10⁻⁶ (licence sensitivity) | DRAFT l.428 |
| P3 κ 0.488 vs 0.956 | E8R E8b "Runs"; E8 runs table (P2) |
| two S2 items corrected by file-reading coders | E8R "Descriptive (T47)" |
| 5 of 11 accidental S1 items DIFFERENT; 4 NONE in S2 all accidental | E8R "Descriptive" item 2; "Pre-registered miss-rate test" note |
| 5/11 vs 8/26, p = 0.31; 9/15 vs 8/26 | E8R "Pre-registered miss-rate test" |
| 137 S3–S5 items | E14S l.1 |
| Banned lexicon | E14PLAN Steps 1 |
| 2,000 resamples; minimum 8; ≤ 10% | E14PLAN Hypotheses |
| NONE 5; κ 0.960; SAME 75, PARTIAL 3, DIFFERENT 54, NONE 5; κ 0.981; 95/35/2 | E14S l.1–3 |
| 5/132 = 3.8%; no SAME item with a cue | E14S l.4; E14R sens (c) |
| 26 of 75 miner propositions with cue | E14S l.13 |
| Table 5 all rows | E14S l.5–11; E14R table (rounded) |
| 69/74, κ 0.850 | E14S l.12 |
| SAME by direction: 40/75 (53%), 35/62 (56%) | E14P l.2–3; E14R post-hoc (75 = 3+40+29+3; 62 = 25+35+2) |
| any match 62/95 vs 9/35, p = 5.9 × 10⁻⁵ | E14P l.4 |
| DIFFERENT 22/44 vs 6/9, p = 0.90 | E14P l.5 |
| "about 45%" not SAME | derived: 1 − 75/137 = 0.45; E14R "SAME rate (55%)" |
| Table 6: S1 0.942 (44/45) | E7R Reliability |
| S2 1.000 (41/41) | E9R "Kind coding of T47" |
| blind I S1 1.000 (67/67), P2 0.956 | E8R runs table |
| blind I S2 0.895, P3 0.488 | E8R E8b runs |
| S3 0.853 | E10R "Final kinds" |
| S1–S3 Claude 0.912; inter 0.960 (116/118) | E11R descriptives; H-E11-2 |
| S4 1.000 / 0.889 / 1.000 (34/34) | E12R "Pre-registered tests" |
| S5 1.00 / 0.89 / 0.88 (55/58) | E13R "Blind runs"; H-E13-3 |
| blind II 0.981; 0.850 (69/74) | E14S l.3, l.12 |
| Cross-family 125 items; 67/81 vs 1/39; p = 2.1 × 10⁻¹⁸; clusters 38/51 vs 1/30, p = 7.1 × 10⁻¹¹ | E11R |
| S4 Claude 17/17 vs 1/17, p = 7.7 × 10⁻⁹ | E12R H-E12-2 |
| S5 Claude 34/40 vs 0/18, p = 3.0 × 10⁻¹⁰; clusters 23/28 vs 0/12, p = 1.1 × 10⁻⁶ | E13R H-E13-2 |
| 0.88–1.00 cross-family | E11R, E12R, E13R |
| HV: 120 items, 222 population, 10 calibration; κ ≥ 0.60; arm < 10 | HVP |
| OM: 222 items; Qwen2.5-72B / Llama-3.3-70B; 30B fallback; temperature 0; seed; κ ≥ 0.60; arm < 10 | OMP |
| Error mention 19/223 | RA l.31 |
| 219 items; 0.422 (acc 0.557) vs 0.841 (acc 0.849); Claude 0.423 vs 0.891 | RA l.33, l.36 |
| No-mention 108/130 vs 6/71, OR 48.6 [19.3, 122.6]; Claude 108/125 vs 2/69, OR 167.4 [43.0, 652.0] | RA l.34, l.37 |
| Error-mention regex terms | `reanalysis.py` l.17 |
| Funnel: 4,603 decisions; 134; 1,764; 989; 677; 348; 184 (the 0.58 ratio was removed in revision 1) | SEL l.7–8 |
| 4,498 unique candidates; S4 994 rows / 949 candidates; S5 1,007 / 947 | DI (7) |
| First S1 round: 892 candidates, 15 accepted, 674 rejected, 203 deferred, no reason codes | DI (7) "T45" line |
| 135 of 184 BOTH reason texts mention "new behaviour"; 4 mention "mismatch" | DI (7) last line |
| Table 7 per-round rows | SEL l.2–6 |
| Table 7 "Other" total 1,532 | derived: 593 + 300 + 146 + 221 + 272 = 1,532 (= 4,603 − 134 − 184 − 989 − 1,764) |
| S5 947 of 12,832 (7.4%) | E13R "Sample"; Threats |
| Miner confidence: IMPL 66/98 (67%), SPEC 58/124 (47%) | SEL l.11–12 |
| Strata 53/65 vs 5/56, OR 40.1 [13.7, 117.2]; 65/80 vs 1/18, OR 49.3 [8.5, 285.7] | SEL l.13–14 |
| Code-first 68 items 34/41 vs 0/27; design-first 155 items 84/104 vs 6/47; 27 of 68; 47 of 155 | DI (4) MERGED lines |
| All six accidental → SPEC design-first | DI (4): annotation strata have ACCID→SPEC 0/22, 0/4, 0/1 |
| S5: 61 items (34/27), 42 fixes, 15 of 20 repos; LOO 8.7 × 10⁻⁶ | E13R |
| S5 blind 24/30 vs 0/10 | E14S l.11 |

## §8 RQ4

| Claim | Source |
|---|---|
| Injected: 28 SPEC + 11 IMPL; 0.94; 0.66–0.70; 0.22 | E4R "Primary" and "দুই দিক একসঙ্গে" table |
| 18 real fixes, 11 repos; 0.86, 0.88; 0.72, 0.70; 0.36 | E6R table; "Item: 18টি … 11টি repo" |
| decided accuracy 0.92 / 0.85 vs 0.91 | E6R Q3 |
| 85 items; D 61, A 24 | E9R Part B "Items" |
| 24/24, 23/24 | E9R H-E9-1 |
| 1 discordant; minimum 5 | E9R H-E9-1 table; PLANS (E9 l.56) |
| 0.845; 0.910/0.896; 0.910/0.903 | E9R "Secondary" |
| 47/61; 12 per labeller | E9R descriptive table |
| 0.976 | E9R "Post-hoc" |
| S3: 40 items, 21 fixes, 8 repos | E10R "Data and runs" |
| 6/6 pairs, 3 items, one cluster, minimum 8 | E10R H-E10-1; cluster table; PLANS (E10 l.50) |
| 8 discordant, p = 0.0039; 2 of 21 clusters, p = 0.25 | E10R H-E10-2; cluster table |
| 0.766; 0.575/0.639; 0.646/0.702; 0.744/0.744 | E10R descriptive table |
| 10 items from 2 fixes, 9 SPEC; all IMPL; R 9/10 | E10R "Exploratory" 1 |
| S4: 36 items; 0.917; 0.944, coverage 0.94; 0 discordant | E12R |
| S5: 0.93 vs 0.81; 0.86 at coverage 0.95; 0 vs 7; p = 0.016; 0.90 | E13R H-E13-4; Macro-F1 table |
| Pooled S3–S5: 0.88, 0.83 (cov 0.98), 0.82 (cov 0.96) | E13R "Pooled" |
| Holm: 0.0039 ≤ 0.025; 0.016 ≤ 0.05 | derived from E10R, E13R p-values; Holm with m = 2 (post hoc) |
| Table 8 S1 0.820, majority 0.371 | E7R "Triage rule" |
| "ranged from 0.575 to 0.917"; "by 0.3" | derived: E10R 0.575 (S3 L3) to E12R 0.917 (S4); E9R 0.910 vs E10R 0.575–0.639 ≈ 0.3 |

## §9 Discussion

| Claim | Source |
|---|---|
| 124 of 222 single-sided fixes changed the contract | DI (1) ALL (SPEC 124, IMPL 98) |
| 68 of 74 accidental fixed in code | derived from RA l.11 |
| about 45% different divergence | see §7 above |
| 0.88–1.00 | see §7 |
| one in five deliberate repaired in code | derived: 27/145 = 0.19 (RA l.11) |
| Counter-example mismatch types and clusters | DI (5) |

## §10 Threats

| Claim | Source |
|---|---|
| 55% SAME | E14R limitations |
| UNCLEAR 4 (GPT), 10 (Claude) | DI (1) ALL |
| Worst case 118/148 vs 6/74 (0.716); 118/144 vs 6/78 (0.743) | DI (6) |
| κ 0.850 | E14S l.12 |
| 41 previewed candidates (S2) | E8R "Remaining threats" |
| 184 vs 134; 7.4% | SEL l.8; E13R |
| 149 clusters / 223 items; 14 repos at 10 | DI (1)–(3) |
| one third code-first, two thirds design-first | derived: 68/223 = 0.30, 155/223 = 0.70 (DI (4)) |
| accidental arms 11–19 | RA l.4–8 (11, 13, 13, 19, 18) |

## §11 Conclusion and §12

| Claim | Source |
|---|---|
| all numbers repeated from §6–§8 | see above |
| licence list | DRAFT l.428 |
| 248 items | DRAFT l.10 |

## Appendix A

| Claim | Source |
|---|---|
| Table A1 sizes | DI (1); E4R; E6R; E9R; E11R; E13R; E14S; HVP; OMP; PILOT |
| 22 decoys | E4R "Secondary" |
| 12 code mutants; codebook v0.5–v0.6 | PILOT §5 H7, H8 |
| Table A2 minima and verdicts | PLANS; E7R; E8R; E10R; E11R; E12R; E13R; E14S |
| Table A3 rows | E6R Q3; E9R; E10R; E12R; E13R |

## Numbers in the draft NOT carried into the manuscript

- Corpus breakdown "E6 25, E7 45, T47 41, T48 40, T49 36, T50 61" (DRAFT l.39) replaced by Table 1.
- Pooled E10 + E12 + E13 Fisher p = 4.2 × 10⁻¹⁶ and cluster p = 4.0 × 10⁻¹⁰ (DRAFT l.352): dropped, as both reviewers asked; replaced by the meta-analysis.
- Pooled E10 + E12 numbers (DRAFT l.330): dropped as redundant.

## Revision 1 (audit AUDIT_P03): new or changed numbers

| Claim (section) | Source |
|---|---|
| GLMM planned model: 219 items, 35 repos, 147 fixes (GPT kinds); fix-cluster SD ≈ 49 (49.4) | `10_paper/journal/analysis/glmm_output.txt` (gpt_kind block) |
| 0 of 147 fixes with mixed direction | `analysis/glmm_blme_output.txt` ("fixes with mixed direction: 0"); `analysis/GLMM_NOTE.md` |
| Priors normal SD 2.5 (fixed effects), 10 (intercept) | `analysis/GLMM_NOTE.md` |
| Fix-level penalised: 71/92 vs 4/55, OR 103.8 [22.2, 485.5] | `glmm_blme_output.txt` (gpt_kind fix-level line and 2×2: kind1 spec1 71, spec0 21; kind0 spec1 4, spec0 51) |
| Fix-level Claude: 72/90 vs 2/54, OR 190.6 [35.1, 1034.9] | `glmm_blme_output.txt` (claude_kind block) |
| BOTH item X17: GPT UNCLEAR, Claude ACCIDENTAL; S1 Claude accidental arm 0/12 or 1/12 | `analysis/items.csv` row X17; DI (1) (X_E7 Claude kinds ACCIDENTAL 12) and RA l.15 (0/11 without X17) |
| 13 repositories in > 1 sample, three in three, none in S5 | DI (6b) |
| Negative control Haldane OR 0.5 [0.1, 2.2] | derived from E14P l.5 counts (22/44 vs 6/9): a = 22.5, b = 22.5, c = 6.5, d = 3.5; OR = 0.54; SE = 0.727; CI exp(ln 0.54 ± 1.96·0.727) = [0.13, 2.24]; agrees with AUDIT_P03 #52 |
| Elicitation 62/137 (45%): DIFFERENT 54 (39%), PARTIAL 3, NONE 5 | E14S l.2 (J3) |
| Codebook misattributions 2/28 per labeller; abstained 15/28 and 13/28; bound 10% | E4R primary table and "মানদণ্ড" P1 |
| Pilot: 11 rule-applied labels; adjudication recorded as human; one relabel delegated to LLM | `08_experiments/E2_labelling/FINAL_LABELS.md` l.10, l.23, l.58 |
| 67/67 and 0.956 include the 25 Phase I items (W1 wrote for 70 items) | E8R runs table (W1 67 + 3 NONE) |
| OM deviation: 15 GB GPU; qwen2.5:14b-instruct Q4_K_M; llama3.1:8b-instruct q8_0; 45,000 vs 60,000 characters | `10_paper/journal/open_models/OM_DEVIATIONS.md` D1; OMP |
| CONTAM: probes, H-C1–H-C4, majority rate 0.559 (124/222) | `10_paper/journal/open_models/CONTAM_PLAN.md`; frozen in `contam_plan_freeze.sha256` |
| Two CC BY-NC 4.0 items (one in S2, one in S3) | `10_paper/LICENSE_REVIEW.md` l.43 (W15), l.57 (V14) |
| H-HV-3 against GPT kinds only | HVP H-HV-3 |
| Pre-registered cluster criterion in S4, S5, cross-family re-coding; S3 cluster table post hoc | `E12_PLAN.md`, `E13_PLAN.md` l.27, `E11_PLAN.md` l.45–46; E10R "Exploratory" item 3 |


## Revision 2 (Review 3, P05): new or changed numbers

New abbreviations: **INC** = `10_paper/journal/analysis/incremental_output.txt`; **INCN** = `analysis/INCREMENTAL_NOTE.md`; **CE** = `analysis/counterexamples.csv`; **TT** = `analysis/type_taxonomy.csv`; **COV** = `10_paper/journal/fixmeta/coverage_output.txt`; **FMN** = `fixmeta/FIXMETA_NOTE.md`; **FM** = `fixmeta/fix_meta.csv`; **R2C** = `manuscript/rev2_checks_output.txt` (script `rev2_checks.py`, this folder, post hoc, read-only on `items.csv`, `fix_meta.csv`, `E2_labelling/e14_match/match_J3.csv`, `match_J4.csv`); **SELO** = `analysis/selection_output.txt`; **CP** = `open_models/CONTAM_PLAN.md`; **E15P** = `08_experiments/E15_ecosystems/E15_PLAN.md`.

Section numbers below are those of revision 2 (old §6 → §5, §7 → §6, §8 → §7, §9 → §8, §10 → §9, §11 → §10, §12 → §11; old §5 → Appendix B; old §6.5 → Appendix C; old Table 7 → Table D1).

| Claim (section) | Source |
|---|---|
| Headline RD 0.733 [0.611, 0.840], pooled repository bootstrap, 10,000 reps, seed 1, 36 repos (abstract "0.73 (0.61–0.84)", §4.5, Table 4, §5 answer, §10) | INC §3 "GPT kinds (S1-S5), item-level" |
| Fix-level 71/92 vs 4/55, RD 0.699 [0.567, 0.812] (Table 4, §5 answer "0.70 [0.57, 0.81]") | INC §3 "GPT kinds, fix-level" |
| Claude item 118/138 vs 2/74, RD 0.828 [0.721, 0.915]; fix 72/90 vs 2/54, RD 0.763 [0.627, 0.880] (Table 4) | INC §3 Claude blocks |
| Pooled-table Haldane OR 45.4 [18.4, 246.6] (shown 247) and Claude 167.6 [52.6, 1359.1] (shown 168 [53, 1359]) | INC §3 |
| Within-sample bootstrap RD [0.618, 0.833] (§5.3) | RA (as in revision 1); repeated in INC §3 last line |
| No fix commit in more than one sample; 13 of 36 repos shared (§4.5) | INC §3 header lines |
| DL OR 40.3 [14.9, 109.4], 98.2 [29.4, 327.9]; MH 83.4, 346.8; Q 2.67, 2.22 (§5.3, now secondary) | RA (unchanged) |
| "fix-level variance not identifiable" replaces "SD ≈ 49" (§5.3) | `analysis/glmm_output.txt` (unchanged; number dropped per Review 3 minor 11) |
| Pooled leave-one-repository-out RD 0.719–0.756 (§5.2) | R2C §1 (GPT kinds; min without fineract, max without kratos) |
| Deliberate arm by type: route 11/11, enum 11/11, auth/scope 9/9, required/optional 7/7 (= 38/38); response schema 48/59; status 8/15; parameter name/location 6/12 (abstract, §5.4, §8.1, §8.4, §10) | INC §1 gpt_kind type table (DELIB->SPEC column); TT for the mapping |
| 9 coarse types from 67 labels; disclosure that the analyst had read the review (§6.6) | INCN §1; INC §1 header |
| MH OR by type 48.7 [16.7, 141.7]; crude 45.4; MH RD 0.695 (shown 0.70); pooled-boot MH RD [0.542, 0.813] (shown [0.54, 0.81]); LOO-repo OR ≥ 39 (39.3–87.8); fine labels 52.9 [7.3, 383.1] (§6.6) | INC §1 gpt_kind |
| LOO log-loss: kind 0.423, type 0.629, fine 0.475; kind added to type +0.232 [0.120, 0.337] (shown 0.23 [0.12, 0.34]; naive-Bayes combination, see DECISIONS D27); added to fine labels +0.071 [0.018, 0.124]; type added to kind +0.036 [−0.016, 0.093] ("nothing reliable") (§6.6) | INC §1 gpt_kind prediction block |
| Kind rule = LLM-forced on 22/37 (V), 36/36 (U), 54/61 (Q) = 112/134 (§6.6) | INC §2 gpt_kind |
| MH OR across LLM strata 8.9 [2.5, 31.1]; 9 kind-right/LLM-wrong items all fix V_E10:P2C11972; without that repository LLM-IMPL stratum 0/9 vs 3/47; fix-level MH OR 1.4 [0.1, 15.5]; 86 fixes; log-loss gain +0.044 [−0.063, 0.171] (shown 0.04 [−0.06, 0.17]) (§6.6) | INC §2 gpt_kind |
| Direction keys: SPEC fixes touch contract tree 124/124; IMPL fixes touch impl tree 97/98; file-level rule on 180 items: agree 140, ambiguous 40, contradict 0 (abstract "checked", C3, §6.5, §9.1) | COV; FMN |
| Package coverage: IMPL DELIB 27/27, IMPL ACCID 67/68 touch impl/; SPEC touch impl/ 49/124 (20 same-file annotation cases); median package size 3–4 impl / 1 contract; SPEC-ACCID median 1 (§6.5) | COV ("[SPEC]", "[IMPL]", "Package size" blocks); FMN |
| Counter-examples DELIB→IMPL 27/145, 21 fixes, 15 repos, max 4 per repo (flagr); by type 7/15, 6/12, 11/59, 1/17, 2/4, 0 in route/enum/auth/required; contract kind spec_file 12/54, openapi 8/50, annotations 5/34; Claude 4 ACCIDENTAL + 3 UNCLEAR (§8.3) | INC §4 DELIBERATE -> IMPL block; CE |
| Typical cases (success status differs; single object vs array; header/filter parameter) (§8.3) | CE rows X35/X39 (status), X66 (array vs single), W03/W12 (header), W24 (filter): descriptive paraphrase of the miner's propositions |
| ACCID→SPEC 6/74, 4 fixes, 4 repos (kratos, harbor, dockstore, answer); types 3 request-body validation, 2 response schema, 1 parameter location; Claude agrees on 2/6; miner confidence 2 on 5/6 (§8.3) | INC §4 ACCIDENTAL -> SPEC block; CE |
| Post-release split: cut-off 2024-09-19 (qwen2.5 release); 81 of 222 SPEC/IMPL items, 53 fixes, 24 repos; dates for 222/222; median 2023-03-30; range 2016-02-09 to 2026-11-08 (§6.4, §9.2) | R2C §3 (committer dates from FM); CP l.69 (release-date table). No kind × direction table computed on these items. |
| Items from shared repositories per sample: S1 28/45, S2 41/41, S3 30/40, S4 26/36, S5 0/61; total 125/223 (§9.3) | R2C §2 |
| SAME rate by original GPT kind: DELIBERATE 49/84, ACCIDENTAL 26/50 (§6.3) | R2C §4 |
| Matchers both DIFFERENT on 54/54 of J3's DIFFERENT; J4 DIFFERENT 57 (§6.3) | R2C §4 |
| Funnel "Other" 1,532 = 677 + 348 + 183 + 135 + 105 + 10 + 74 (Table D1 caption) | SELO l.7 |
| "Every PASS verdict had at least 10 items in each arm" (§4.5) | smallest PASS arms: E8b pooled accidental 10 (§6.2); S1 accidental 11, S3 13 (Table 3); S4 GPT 17/19, Claude 17/17; S5 18 (Table 3, §6.4); cross-family 39; E14 26 (Table 5) |
| Optional stopping: p = 1.8 × 10⁻⁶ < α/2 = 0.025 (§9.2) | E8b p (revision-0 trace: E8R) ; α split is arithmetic |
| Table 8 values rounded to two decimals (0.845→0.85, 0.896→0.90, 0.903→0.90, 0.766→0.77, 0.575→0.58, 0.639→0.64, 0.646→0.65, 0.702→0.70, 0.744→0.74, 0.917→0.92, 0.820→0.82, 0.371→0.37); coverage 0.98 / 0.96 in pooled row | revision-0 trace rows for Table 8 (E9R, E10R, E12R, E13R); coverage from §7.2 text (unchanged) |
| Intro pilot paragraph: 26 of 161 harness violations; 30 of 112 needed both sides | revision-0 trace for old §5 (E1/E2 sources), unchanged numbers |
| E15 status "drafted for pre-registration; not run" (§8.5, §9.3, §10) | E15P "Status" paragraph |
| Removed: "fix-cluster SD ≈ 49"; I² from abstract and §10; within-sample RD as headline; P015 citation sentence in §3.1 | — |


## Revision 3: new or changed numbers

**HVA** = `10_paper/journal/human_validation/HV_AMENDMENT_1.md`; **RC** = `manuscript/REFCHECK_P09.md`.

| Claim (section) | Source |
|---|---|
| Cue-free arm: 24 items (F01–F24) outside the main 120 and calibration 10; allocation S1 6, S2 3, S3 3, S4 3, S5 9; primary match SAME and no banned cue; descriptive; X/W writer caveat (§6.4, §9.1, Figure 1) | HVA A1 |
| Joint-discussion adjudication; both annotators know the hypothesis; per-annotator H-HV-2 (§6.4, §9.1) | HVA A2 |
| P001: 63% of failures; half (73) of 147 faults analysed in 11 APIs (§1) | RC row 8 (P001 §4.1–4.2) |
| P004: almost 99% of over 1,000 APIs.guru specifications, side analysis (§1, §3.1) | RC rows 11–12 (P004 §4.6) |
| P018: 228 endpoint methods, 2,795 parameters, 502 responses missing in 15 APIs; 4 confirmed constraints (§3.2) | RC row 19 |
| Tan2012: 5 confirmed inconsistencies, 1 fixed in code, 4 in comments (§3.3) | RC row 28 / §0 item 1 |
| RBCTest: 46 mismatches in 19 APIs (§3.4) | RC §3(ii) |
| Bavaresco2025: 20 NLP evaluation tasks (§3.5) | RC §3(iii) |
| Cochran's Q 2.67 / 2.22 (unchanged), now attributed to Cochran1954 (§5.3) | RA; RC row 48 |
| Removed in the trims: the full error-mention and banned lexicons (they are in `leakage_check.py` and `score_e14.py`) | — |

## Revision 3.1: open-weight replication (§6.4, Table 6, A3)
| Number | Source |
|---|---|
| H-OM-1 INSUFFICIENT; primary final 49 DELIBERATE / 4 ACCIDENTAL / 169 UNCLEAR; SPEC 35/49 vs 1/4; within-pair κ 0.096; parse failures 5 | `open_models/om_score_output.txt`, pair O1/O2 |
| Secondary 150 / 1 / 71; κ 0.302; parse failures 0 | `om_score_output.txt`, pair O3/O4 |
| H-OM-2 κ 0.245 (41/53), Claude 0.265; secondary 0.033 (109/151), Claude 0.037 | `om_score_h2_addendum_output.txt` (D5) |
| 176 truncated, 119 with no implementation visible, 46 complete; 20 vs 1 and 39 vs 1 on complete items | `om_truncation_posthoc_output.txt` (post hoc) |
| Determinism 169/171 kinds, κ 0.949, 96/171 raw identical | `OM_DEVIATIONS.md` D5 (computed from `codes_O4*.csv`, `raw_O4*.jsonl`) |

## Revision 3.1: contamination (§6.4, §9, A3)
| Number | Source |
|---|---|
| dir_bare 98/222 = 0.441 vs 0.559, answered SPEC 0 (both coders); McNemar p 0.312 (O1), 1 (O2) | `open_models/contam_score_output.txt` |
| H-C3 O1 mean 0.0149, p 0.0267; O2 p 0.842; near-exact 0/222, exact 0 | same |
| H-C4 S-post open kinds 14/19 vs 0/0 (n = 81) INSUFFICIENT; GPT kinds 38/51 vs 3/30, p 9.44e-09, RD 0.645 [0.411, 0.840] PASS | same |
| 81 items / 53 fixes / 24 repositories post 2024-09-19 | unchanged (fix_meta; earlier revision) |

## Revision 3.1: S6 (E15)
| Number | Source |
|---|---|
| 16 repos; ts 1,500 / py 1,393 decisions; 64 items (SPEC 35, IMPL 27, BOTH 2) | `08_experiments/E15_ecosystems/summary_e15.json`, `e15_score_output.txt`, E15_DEVIATIONS ED7 resolution |
| matcher κ 0.944; coder κ 0.922 | `e15_score_output.txt` |
| H-E15-1 20/24 vs 0/12, p 1.45e-06, RD [0.588, 1.000]; py 12/15 vs 0/7; ts 8/9 vs 0/5 | same |
