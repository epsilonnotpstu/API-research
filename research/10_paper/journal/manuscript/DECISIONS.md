# DECISIONS: P01 (EMSE manuscript, first full draft)

Log of editorial and analytic decisions taken while writing `R1_emse.md` (2026-12-04/05), so revisions can be made consistently. Open questions for the supervisor are at the end.

## Structure and naming

- **D1. Title** changed to "Spec or Bug? *What Predicts* Which Side Developers Repair …" (both reviews: "Predicting" over-promises given the negative triage result).
- **D2. RQ renumbering.** Draft RQ1 Visibility → RQ1; draft RQ3 Predictors → **RQ2**; draft RQ5 Robustness → **RQ3** with sub-RQs 3a leakage, 3b instrument (model family, human, open models), 3c trivial cues and selection, 3d generalisation; draft RQ2 Triage methods + RQ4 Hybrid → **RQ4** (triage). Reason: central claim first, triage last and demoted (R1-M6). Content of every draft RQ is preserved.
- **D3. Sample names.** Disjoint confirmatory samples S1–S5 = E7 new (X), T47 (W), E10/T48 (V), E12/T49 (U), E13/T50 (Q). Studies are named by role ("direction-blind re-description I/II", "cross-family re-coding", "hybrid override", "fallback"). The E/T inventory is only in Appendix A.
- **D4. Method names.** M1 → "zero-shot LLM (LLM-abstain)", M1F → "forced-choice LLM (LLM-forced)", M2 → "intent-evidence codebook", R → "kind rule", HYB → "hybrid override", FB → "fallback".
- **D5. Phases.** Phase I = pilot, E4, E5, E6, E7 exploratory set. Phase II = S1–S4 plus E8/E8b, E9, E11. Phase III = S5 (E13), E14, journal post-hoc analyses, HV, OM, GLMM. S5 is put in Phase III as the generalisation sample, although it was pre-registered like the others.

## Statistics

- **D6. Primary summary** = random-effects meta-analysis + repository-cluster bootstrap RD over the five disjoint samples (RA), explicitly labelled **post hoc**. The pre-registered per-sample Fisher tests are described as "the confirmatory evidence"; the meta-analysis as "how large". This follows the task brief while staying honest about pre-registration status.
- **D7. GPT kinds primary, Claude kinds as check** (as in `reanalysis.py`). The Claude numbers are stronger; we do not headline them.
- **D8. Pooled E10+E12+E13 Fisher p (4.2e-16) dropped** everywhere (both reviewers). Pooled E10+E12 numbers dropped as redundant.
- **D9. Where human results go.** When HV is scored, H-HV-2 should become the *first* row of RQ2/RQ3 evidence (R2-M1.2 asks for it as primary). Placeholders are currently in §7.4, Table 6, Abstract, §10.1, §11. If H-HV-1 or H-HV-2 fails, the Abstract, §9 and §11 must be rewritten, not just filled in.
- **D10. Holm** applied post hoc only to the two triage comparisons with ≥ 5 discordant items (E10 H-E10-2 reverse, E13 H-E13-4). H-E10-2 was pre-registered in the FB > M1F direction; the reverse p (0.0039) is a derived quantity, and §8.3 now says so explicitly.
- **D11. New descriptive script** `describe_items.py` (+ output) written in `manuscript/` because some requested descriptives (items per repo/cluster, contract-style strata, counter-example counts, worst-case UNCLEAR) were not in any existing output. All are post hoc and descriptive. It reads `analysis/items.csv` read-only. Contract-style merge: `annotations`, `jvm_annotation`, `jvm_annotations` → code-first; `openapi`, `spec_file` → design-first (the key files use inconsistent labels).
- **D12. "about 45%" elicitation figure** = 1 − 75/137 SAME (first matcher). E14_RESULTS says "SAME rate (55%)".

## Content choices

- **D13. Running example**: X04 (cwms-data-api, DELIBERATE → SPEC) and X13 (basyx, ACCIDENTAL → IMPL). Quoted text is the *miner's proposition* (our text), not upstream code; identifiers only.
- **D14. Specificity** demoted to §6.5 "secondary, partly exploratory"; not modelled jointly (R1-m5 alternative "drop or model jointly" → we demoted).
- **D15. RQ1** kept but short (Phase I, exploratory), with setup, noise-floor rule and denominators added (R2-M11, minors 15–16). Not developed into a study of the real items.
- **D16. Triage** framed as negative (R1-M6 "demote" option).
- **D17. Normative claims softened**: "Testing tools should stop assuming the implementation is wrong" replaced by "should treat contract repair as a first-class outcome"; §9.1 says the recommendation is not evaluated.
- **D18. LLM design decisions disclosed** in §10.2 and §12 (R2-M10.5). The list (E8b B1, E10 addendum, T50b continuation, E14/HV/OM plans) comes from the results headers ("supervisor-delegated").
- **D19. Companion studies**: overlap statement says "none of the 248 items is analysed there". ⚠️ This is taken from the draft's description ("the present study is the only one of the three that concerns the repair direction") and was **not verified against the companion studies' data** — supervisor/author must confirm.
- **D20. Unsourced numbers removed**: Herzig et al. "a third" (no file source) replaced by qualitative wording.

## Open questions for the supervisor

1. **Funnel vs E13 counts.** `selection_output.txt` gives 1,007 reviewed decisions for T50, while `E13_RESULTS.md` says 947 of 12,832 candidates reviewed. The manuscript reports both in different places (Table 7; §7.5 and §10.3). Probably T50b decisions are included in the log; please reconcile or add a footnote.
2. **S1 funnel row incomplete.** Table 7 shows 21 accepted candidates for the S1 round (`review_decisions2.csv` = T46?), but S1 has 36 fix clusters; T45 decisions seem not to be in the logged file. Table 7 labels the row "S1 (logged rounds)". Confirm and, if possible, add the T45 log.
3. **FDRRestTest** (§3.4) has no reference key (carried from the draft). Practitioner drift tools and "LLM test-amplification studies" also uncited.
4. **GLMM** (`analysis/glmm.R`) has not been run; `[[PENDING-GLMM]]` placeholders in §4.5 and §10.3. If it is run, decide whether it replaces the meta-analysis as primary.
5. **CC BY-NC excerpts** (Review 2 minor 28): no sensitivity analysis without them was computed.
6. **Word count**: ~14.7k words in the file including tables, references and appendix; ~12.9k from §1 to §12. Within the 12–15k target; EMSE length limits not yet checked (plan §1).
7. **Abstract** contains one `[[PENDING-HV]]`. If HV is not done by submission, replace with a limitation sentence.
8. **Figures** are specified in text (Figure 1 box diagram, Figure 2 forest plot). Figure 2 needs a new plotting script (old `figures/make_fig_kind.py` plots overlapping rows and should not be reused).

## Status of the open questions above after revision 1 (2026-12-05)
- Q1 (947 vs 1,007) and Q2 (first S1 round): resolved; Table 7 now gives decision rows and unique candidates, and the first S1 round (892 candidates, 15 accepted, no reason codes) is reported in the text (DI (7)).
- Q4 (GLMM): resolved; planned model degenerate, penalised fix-level model reported post hoc in §6.3 (D21).
- Q6 (length): after revision 1 the file has ~16.3k words; §1–§12 ~14.3k. Above the 12–15k target for the whole file; trimming candidates: §3 related work, §9.2, Appendix A3.

- **D21. GLMM.** Following `GLMM_NOTE.md`: the planned item-level GLMM (repository + fix intercepts) is reported as degenerate with its cause (direction is fix-level; 0 of 147 fixes mixed; fix SD ≈ 49). The penalised fix-level model (blme, repository intercept, sample fixed) is reported as a post-hoc, model-based check, not as the primary summary. Item-level repository-only estimates (267.8, 584.9) are not reported in the paper, because they ignore the fix structure.
- **D22. New placeholders.** `[[PENDING-CONTAM: …]]` (§7.4, §7.6, §10.2, §11) for the frozen memorisation-probe plan. `[[PENDING-GLMM]]` removed everywhere.
- **D23. "Five disjoint samples".** Wording is now "five disjoint samples mined after the hypothesis was frozen"; per-sample pre-registered tests exist for S1, S3, S4, S5; S2 only pooled with S1.

## Audit responses (AUDIT_P03, revision 1)

Every non-OK row, plus OK rows that carried a suggestion. "Fixed" = text changed as the auditor asked or equivalently. No item was silently skipped.

| # | Verdict | Response | Where |
|---|---|---|---|
| 2 | UW | Fixed. "Five disjoint samples mined after the hypothesis was frozen"; S2 has no per-sample test; §10.4 lists the pre-registered tests explicitly. | Abstract, §4.1, Table 3 note a, §6.2, §6 answer, §10.4, §11, Table A2 |
| 4 | ERROR | Fixed. Cue-free only for the last three samples. | Abstract |
| 8 | MINOR | Fixed. "In every check completed so far". | Abstract conclusion |
| 9 | UNVERIFIABLE | Kept, flagged. The figures come from the draft; no copy of P001/P004 full text is in the repository (searched `01_discovery/raw/verify/_abstracts_dump.txt`, `E1_pilot/P001_empirical_findings.md`: not found). Supervisor must check against the papers. | NUMBER_TRACE §1 |
| 11 | MINOR | Fixed. Abstract says "public" services; §12 names the two CC BY-NC 4.0 items (one in S2, one in S3) as not open-source. Elsewhere "open-source" describes the repositories, which is true for all but those two parent states; left as is. | Abstract, §12 |
| 12 | ERROR | Fixed. C3 now: direction-blind in two pooled tests covering every sample, cue-free for S3–S5. | §1.3 C3 |
| 13 | MINOR | Fixed. "at the level of fix clusters where this was tested (S3–S5 and the cross-family re-coding of S1–S3)". | §1.3 C3 |
| 14 | UW | Fixed. "for every mining round that logged reason codes (all except the first round of S1)". | §1.3 C5 |
| 15 | UNVERIFIABLE | Kept. Byte-for-byte reproduction is a claim of the draft and of `reproduce/`; it must be re-run before submission (author action). | §1.3 C5, §12 |
| 18 | MINOR | Fixed. Phase II lists S1–S4; S5 is in Phase III with its own pre-registered test. | §4.1 |
| 26 | ERROR | Fixed. X17 is UNCLEAR (GPT) but ACCIDENTAL (Claude); the effect on S1's Claude arm (0/12 or 1/12) is stated. | §4.4, §7.5 |
| 28 | ERROR | Fixed. Cluster test = part of the primary criterion in S4, S5, cross-family re-coding; S3 cluster table post hoc (footnote b); S1/S2 none. Verified in `E11_PLAN.md` l.45–46, `E13_PLAN.md` l.27, E10R. | §4.5, Table 3 |
| 33 | UNVERIFIABLE | Resolved from `E2_labelling/FINAL_LABELS.md` (l.10, 23, 58): text now says supervisor adjudication recorded as human, one relabel delegated to an LLM agent, 11 labels by rule; only the Codex labeller is called blind. | §5 |
| 34 | UW | Fixed. Direction-aware post-hoc coding formed the hypothesis; 11/15 vs 0/10 attributed to the later blind S1 coders. | §6.1 |
| 38 | MINOR | Fixed. "Q has little power … only that we found no evidence of disagreement". | §6.3 |
| 39 | MINOR | Fixed. Bootstrap described as resampling repositories *within* samples; cross-sample dependence stated (§4.5, §10.3); "cluster-robust" removed; fix-level GLMM with a repository intercept across samples added as a check. | §4.5, §6.3, §6 answer, §10.3 |
| 45 | MINOR | Fixed. Row relabelled "S1 + 25 Phase I items"; §7.2 comparison likewise. | Table 6, §7.2 |
| 47 | MINOR | Fixed. Mapping H-blind-1/2 = H-E14-1/2 added (§7.3 and Table A1); "error-prone" added to the lexicon. | §7.3, App. A |
| 51 | MINOR | Fixed. 62/137 (45%) not SAME; DIFFERENT 54 (39%), PARTIAL 3, NONE 5. | §7.3, §9.1 |
| 52 | UW | Fixed. "found no association (one-sided p = 0.90; OR 0.5 [0.1, 2.2]); only 9 accidental items; consistent with … but does not show this". §9.1 and §9.4 reworded to "small post-hoc check … showed no association". OR derived by hand (NUMBER_TRACE). | §7.3, §9.1, §9.4 |
| 55 | MINOR | Fixed. H-HV-3 against GPT kinds; Claude κ descriptive. | §7.4 |
| 56 | UW | Fixed. OM deviation D1 disclosed (15 GB GPU; qwen2.5:14b Q4_K_M, llama3.1:8b q8_0; below the fallback tier; 45,000-character context; FAIL/INSUFFICIENT may reflect capacity). | §7.4, Table A1 |
| 57 | ERROR | Fixed. Memorisation probes described as pre-registered and pending (`CONTAM_PLAN.md`, `contam_plan_freeze.sha256`), with `[[PENDING-CONTAM]]` placeholders; identifier obfuscation still unplanned. | §3.6, Fig. 1, §4.1, §7.4, §7.6, §10.2, §11, Table A1 |
| 59 | MINOR | Fixed. "4,603 decisions on 4,498 unique candidates"; first S1 round reported (892/15). Recomputed by me in DI (7). | §7.5 |
| 60 | MINOR | Fixed. Table 7 shows rows with unique candidates in parentheses (S4 994 (949), S5 1,007 (947)). | Table 7 |
| 62 | UW | Fixed (reframed). The 184 are described as candidates that changed both artifacts to a new behaviour; whether they resolved a pre-existing mismatch is "not established"; 0.58 removed; §7.6, §9.5, §10.3 weakened accordingly. **Numeric note:** the auditor reports 152/184 reasons reading "Both surfaces adopt new behaviour"; my own case-insensitive substring count of "new behaviour" gives 135/184 (DI (7)), and both of us find 4 mentioning "mismatch". The difference is the matching rule; I report my traceable count (135). | §7.5, §7.6, §9.5, §10.3, §11 |
| 66 | ERROR | Fixed. "survived direction-blind re-description in two pooled tests …, cue-free in S3–S5 (where only S5 was large enough to pass alone)". | §7.6, §11, §10.1 |
| 67 | MINOR | Fixed. "server-error vocabulary" (and the regex list now includes *npe* and literal 5xx codes, #58). | Abstract, §1.3, §7.6, §11 |
| 68 | ERROR | Fixed. "few misattributions (2 of 28 per labeller, within the pre-registered 10% bound) but abstained on about half (15 and 13 of 28)". | §8.1 |
| 70 | MINOR | Fixed. Cross-reference changed to "next paragraph". | §8.2 |
| 74 | OK (suggestion) | Done. "in a post-hoc analysis" added. | §9.2 |
| 75 | MINOR | Fixed. "single-sided items … were repaired in the contract". | §9.1 |
| 79 | MINOR | Fixed. "after the coder outputs were frozen and before any score was printed". | §10.2 |
| 81 | ERROR | Fixed. 13 of 36 repositories in more than one of S1–S4 (three in three; none in S5); verified in DI (6b). | §10.3, §4.5 |
| 84 | UNVERIFIABLE | Kept, flagged (= D19). The companion-study overlap statement needs the author's confirmation. | §12 |
| 85 | MINOR | Fixed. "28 SPEC items (E4) + 11 IMPL items (E5 v3)". | Table A1 |
| 46, 58, 76 | OK (notes) | #58 regex list completed; #46 and #76 accepted as is (the auditor marked them acceptable). | §7.5 |

**Counts.** 31 of 31 ERROR/UW/MINOR items fixed; of the 4 UNVERIFIABLE items, 1 resolved from a source (#33) and 3 kept with a flag because they cannot be checked inside the repository (#9, #15, #84). No item disputed; one numeric difference in method noted (#62: 135 vs 152, matching rule).
