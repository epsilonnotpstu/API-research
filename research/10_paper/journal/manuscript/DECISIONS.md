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
