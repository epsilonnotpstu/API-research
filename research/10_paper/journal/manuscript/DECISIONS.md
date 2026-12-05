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


## Revision 2 (Review 3, P05; 2026-12-05)

- **D24 Title.** "Spec or Bug? Divergence Kind and the Side Developers Repair When a REST API and Its Contract Disagree". "What predicts" is dropped (Review 3 M5.3), because kind does not demonstrably add to an LLM's guess (§6.6).
- **D25 Renumbering.** Old RQ1 (fuzzing pilot) became one paragraph in §1 plus Appendix B. RQ2–RQ4 became RQ1–RQ3, and RQ2e (incremental validity, post hoc) was added. Sections §6–§12 became §5–§11. Old §6.5 moved to Appendix C, and old Table 7 to Appendix D (Table D1). The renumbering was done mechanically: every "Section(s) N" reference was mapped by a script, with explicit cases 7.6 → 6.7, 8.1/8.2 → 7.1 and 8.3 → 7.2. The script printed the full mapping, which was checked. The revision-1 manuscript is kept as `R1_emse_rev1.md`.
- **D26 Headline.** The primary interval is the pooled repository bootstrap of the risk difference. DL, MH, Q and the penalised model are secondary and appear in the §5.3 text. I² no longer appears in the abstract, §5.3 text or §10.
- **D27 Log-loss figure.** The "+0.23 [0.12, 0.34]" given in the task matches INC's naive-Bayes type+kind model. The cell model ("cell→type") gives +0.242 [0.141, 0.342]. We report 0.23 because it was specified; both intervals exclude 0.
- **D28 Contamination.** We report n = 81 for S-post, plus fixes, repositories and the date distribution, all from `rev2_checks.py`. No kind × direction table was computed on S-post, because that is the pending H-C4. The cut-off 2024-09-19 is the plan's latest open-model release date (CP l.69).
- **D29 HV amendments.** They are written only as "planned amendment, pending approval", with `[[PENDING-HV-AMEND: …]]`. The text states that they are not part of the pre-registration until approved and frozen.
- **D30 Placeholders added.** These are `[[PENDING-HV-AMEND]]`, `[[DATES-OF-USE]]`, and two `[[AUTHORS: …]]` items (full fix diffs; git-history deposit). Current counts: PENDING-HV 11, PENDING-HV-AMEND 1, PENDING-OM 8, PENDING-CONTAM 5, DATES-OF-USE 1, AUTHORS 4 (incl. byline), ARCHIVE-DOI 1.
- **D31 Length.** The word count covers the body from "1 Introduction" to the end of "11 Declarations", before References. It is 13,993 words, against 14,299 in revision 1. Every cut is listed in RESPONSE_MAP (Revision 2, presentation). No number was dropped that the text still relies on. The P015 sentence in §3.1 was removed, and with it the [P015] key.
- **D32 Counter-example examples.** These are paraphrases of the miner's propositions in `counterexamples.csv` (rows X35/X39, X66, W03/W12, W24). They introduce no new kind judgement and quote no upstream code.

## Review 3 responses

Every major and minor point, with its handling. "Not done" and "disputed" give the reason. The detail per item is in RESPONSE_MAP, "Revision 2".

| Item | Status | Reason or note |
|---|---|---|
| M1.1 coverage | Done | `coverage.py` (FMN). |
| M1.2 rebuild packages mechanically | **Not done** | It needs new packaging and LLM runs beyond this manuscript task. The text says that only mechanically rebuilt packages close the path (§6.5, §9.1). Recommended to the owner as the next robustness study. |
| M1.3 threat in §4.3 | Done | |
| M2.1–2.2 type taxonomy, kind within type | Done | The taxonomy is not fully blind: the analyst had read M2. This is disclosed in §6.6. |
| M2.3 conditional on LLM | Done | The result is negative and reported as such. Kind is reframed throughout. |
| M3.1 mechanical direction check | Done | The check is file-level, not hunk-level. The 40 ambiguous items are a stated limitation. |
| M3.2 human audit | **Partly** | FMN plans a hunk-level or human check of the 40 undecided items with HV. A human audit of the acceptance decisions is not planned. Stated in §9.1 and §9.3. |
| M3.3 code 40 BOTH rejections | **Not done** | Still planned (§6.5, §9.3). Not part of any frozen plan. |
| M4.1, M4.3, M4.4 | Done | |
| M4.2 sparse-data method; penalised model co-primary | **Disputed in part** | The fix-level penalised model has near-separation in the accidental arm (4/55; Claude 2/54), so its Wald interval (OR 103.8 [22.2, 485.5]) depends on the prior and is less robust than the bootstrap RD. We keep it as a check. MH statistics with a pooled repository bootstrap are in INC (MH RD 0.757 [0.615, 0.855]). They are not reported in the text, because the MH OR bound is infinite in 14% of resamples. A separate cluster-robust MH variance was not implemented (INCN §3). |
| M5.1 definitional accidental arm | Done | |
| M5.2 qualitative analysis of counter-examples | **Partly** | The descriptive, mechanical analysis is done (§8.3). Human open coding of diffs and messages is not done; it requires a human and is named as the next step (§8.3, §10). |
| M5.3 title | Done | D24. |
| M6.1, M6.2, M6.4 | Done | |
| M6.3 probes against proprietary models | **Not done** | There is no frozen design for proprietary probes, and adding one is an owner decision under the pre-registration rules. Recommended to the owner. The text says the probes test the open models only. |
| M7.1, M7.2, M7.4 | Done | |
| M7.3 run 32B tier | **Not done** | The available GPU (15 GB) cannot run it (OM_DEVIATIONS D1). Owner decision: faculty PC or rented GPU. |
| M8.1, M8.2 | Done as **planned amendment, pending approval** | As instructed. Nothing is presented as done. |
| M8.3 κ CI lower bound, AC1 | **Not done in text** | Forwarded to the supervisor as a candidate third element of the HV amendment. The H-HV-1 placeholder already asks for the CI. |
| M8.4 | Done (disclosure extended, §9.2) | |
| M8.5 recruitment, ethics | **Open** | `[[AUTHORS: …]]` in §11. |
| m1, m2, m4, m7–m12, m14, m16, m19, m21–m22 | Done | |
| m3 abstract placeholder | **Disputed in part** | The density points are done. The HV placeholder must stay until HV is complete, because the result cannot be written before it exists. Submission is to wait for HV, as the reviewer says. |
| m5 cue-rank terciles | **Not done** | `items.csv` holds no candidate rank. It would have to be joined from the frozen S5 pool and review logs, and that join has not been specified. Suggested as a supervisor task. |
| m6 dates of use | **Placeholder** | It needs the git log, and the hard rules forbid running git. `[[DATES-OF-USE]]` is in §4.3. |
| m13 one lexicon | **Partly** | Two of the three lists are frozen instruments (E14 banned list; leakage-check list), so they cannot be unified after the fact. §6.1 explains why they differ. |
| m15 DIFFERENT examples | **Partly** | Matcher agreement was added (54/54). Examples were not added, for length and because they would quote writer propositions at length. |
| m17 Table 8 | **Partly** | Decimals harmonised. Coverage was added for the pooled row; decided accuracy was not added, because it is not available per labeller for every row from one source. |
| m18 S3 clusters in table | **Partly** | "2 of 21 clusters" was added to the row label. A full cluster table was not added. |
| m20 deposit git history | **Placeholder** | `[[AUTHORS]]` in §11 (owner decision). |
| m23 diffs in archive | **Placeholder** | Changed-file lists are archived. Full diffs are an owner decision (licences). |
| m24 references | **Flag** | Baltes2026 was verified by Crossref in revision 0. arXiv2607_12101 and arXiv2609_27806 come from the existing bibliography and were not re-verified this round; check before submission. |
| §6 evidence-status table | **Not done** | Length. Tables A2–A3 serve this purpose. |
| §6 figures (PRISMA, mosaic, pipeline) | **Not done** | Figures 1–2 remain specifications. Figure 1 was compacted, and Figure 2 now has an RD panel. Drawing the figures is left to the conversion to svjour3. |
| §6 Table 6 restructure | **Not done** | Length and time. Suggested for the next round. |

**Disputed points (summary).**
1. M4.2: the penalised fix-level model is not promoted to co-primary, because of near-separation.
2. m3: the HV placeholder stays in the abstract until HV is complete.

Everything else is done, partly done for a stated reason, or left as a placeholder for an owner decision.


## Revision 3 (REFCHECK_P09; HV amendment 1; 2026-12-05)

**Status of the edit.** Revision 3 was prepared in two sessions. The first stopped at a usage limit before anything was written to `R1_emse.md`: all edits up to then were in a scratch copy. They were checked and applied together in the second session. The manuscript was never left half-edited.

- **D33 Citation fixes.** Every OVERSTATED or WRONG row of REFCHECK_P09 (rows 2, 3, 8, 11, 12, 17, 19, 25, 28, 34, 37, 48) uses the suggested wording or a close variant faithful to the source. The minor OK precisions for rows 9, 32 and 35 are also applied. See the table below.
- **D34 Related work added.** Only REFCHECK-verified entries are used, and only where they serve the argument:
  - RBCTest strengthens the §3.4 gap claim: it detects mismatches but attributes none to a side.
  - LogiAgent is cited with RESTifAI.
  - LlamaRestTest and AutoRestTest are the LLM-based testers in §3.1.
  - LRASGen covers LLM specification generation in §3.2.
  - C4RLLaMA (Rong2025) is the comment–code rectifier in §3.3; it implicitly chooses a side.
  - Bavaresco2025 covers task-dependent LLM–human agreement in §3.5 and supports the human validation.
  - Not added, for length: RESTSpecIT, DocPrism, OOPS, Colavito2024, Wang2024. They would repeat points already made.
- **D35 Tan2012 as a data point.** The corrected sentence keeps @tComment's 1-in-code / 4-in-comment split of five confirmed inconsistencies, as REFCHECK suggests. We did not add an interpretive sentence, for length.
- **D36 HV amendment 1.** The text now follows `HV_AMENDMENT_1.md` (approved and hash-frozen before any human label existed):
  - A 24-item descriptive cue-free arm, allocated X6/W3/V3/U3/Q9, with the X/W writer caveat.
  - Joint-discussion adjudication between the two annotators.
  - Both annotators know the hypothesis. This is stated as a limitation in §6.4 and §9.1.
  - Per-annotator H-HV-2 analyses as the mitigation.
  - The revision-2 "planned amendment, pending approval" paragraph and the `[[PENDING-HV-AMEND]]` placeholder are removed.
  - **Correction:** revision 2 said the annotators never see "the hypotheses", and HV_PLAN describes them as software engineers or graduate students. Per the amendment, the annotators are the owner and their supervisor. The text now says "both members of the project team … both know the hypothesis". The material shown to them still contains neither direction nor LLM codes. The amendment notes that the owner may still switch to a hypothesis-blind third person when annotation starts; if so, §6.4 and §9.1 must be updated.
  - New placeholders: per-annotator H-HV-2, and cue-free arm results (both PENDING-HV).
- **D37 Stray code fence.** The duplicate closing fence after Figure 1 (old line 159) is removed. It came from the revision-2 Figure 1 replacement, which kept the original closing fence. The figure now reads "human validation (120 + 24 cue-free)".
- **D38 Length.** The new text added about 340 words. Cuts:
  - shortened cue lexicons in §6.3 and §6.5 (the full lists are in the archived scripts);
  - §3.3 and §3.5 closing sentences, the §4.1 Phase III bullet and the §1 pilot paragraph;
  - the OM deviation sentence, §8.1 and §8.2 (the "Freeze and disclose" paragraph dropped; C5 covers it);
  - the conclusion's list of extensions;
  - redundant sentences in §2.2, §2.3, §3.7, §4.5, §5.3 and §6.7.
  No number used elsewhere was dropped.
  Body 13,998 words; abstract 299.

## REFCHECK_P09 responses

| Row | Key | Verdict | Action |
|---|---|---|---|
| 2 | Arcuri2019 | OVERSTATED | Applied. "originally in white-box mode [Arcuri2019] and later also black-box [Arcuri2021]"; Arcuri2021 also added to the §1 list. |
| 3 | P006 | OVERSTATED | Applied. RESTler is moved out of the contract-violation list: "while RESTler reports server errors on stateful request sequences". |
| 6 | MartinLopez2021 | OK (optional) | Not applied. The demo-track label was not confirmed by REFCHECK. |
| 8 | P001 | OVERSTATED (minor) | Applied ("half of the 147 faults analysed in 11 of these APIs"). |
| 9 | P001 | OK (re-anchor) | Applied. The claim is cited from the paper itself (open challenge #1), no longer from the replication package. |
| 11 | P004 | OVERSTATED | Applied ("a side analysis that ran Schemathesis on over 1,000 public specifications reported some mismatch in almost 99%"). |
| 12 | P004 | OVERSTATED | Applied (suggested wording). |
| 14 | P003 | OK | Kept "a main". |
| 15 | Kim2024 | OK | LLM-based testers added after it (D34). |
| 17 | Barr2015 | WRONG | Applied. 5xx is an implicit oracle; schema violations are a specified oracle. |
| 19 | P018 | OVERSTATED | Applied with the exact counts (228 / 2,795 / 502; 4 confirmed constraints). |
| 21 | arXiv2609_27806 | OK (optional "asymmetrically") | Not applied, for length. "validating each against the other" is not wrong per the row. |
| 23 | P032 | OK (pin v4) | Applied in the references line. |
| 25 | DiLauro2021 | OVERSTATED | Applied; DiLauro2022 added. |
| 28 | Tan2012 | WRONG | Applied (D35). |
| 29 | Wen2019 | OK (optional) | Not applied, for length. |
| 32 | Aghajani2019 | OK (minor) | Applied. |
| 34 | Anvik2006 | OVERSTATED (minor) | Applied ("or components" removed). |
| 35 | arXiv2512_08706 | OK (precision) | Applied ("classify failing tests with domain experts"; "stem from business rules"). |
| 37 | Ahmed2025 | OVERSTATED (minor) | Applied (task vs sample signals separated). |
| 40 | Baltes2026 | bib detail | Applied (32(2), art. 64; online 2026, issue 2027). |
| 48 | Higgins2002 | OVERSTATED (attribution) | Applied. Q is now attributed to Cochran1954, and Higgins2002 is cited for Q's low power. The suggestion to "also consider reporting I²" is **not applied**: Review 3 (M4.3) asked to de-emphasise I², and with five sparse tables it adds nothing beyond Q. |
| §2(a) | FDRRestTest, drift tools, test amplification | — | Not reinstated (removed in revision 2). |
| §2(a) | Mantel–Haenszel, Haldane | — | Not cited. REFCHECK did not verify these references. |
| §3 | Ed-douibi EDOC 2018 | not verified | Not cited. |

## Revision 3.1 (open-weight results filled in; 2026-12-05)
- **D39 OM results.** The `[[PENDING-OM]]` placeholders were filled from `open_models/om_score_output.txt` (the single frozen-scorer run, after `om_outputs_freeze.sha256`) and `om_score_h2_addendum_output.txt` (OM_DEVIATIONS D5).
  - The changes are in §6.4, Table 6, the Answer to RQ2, §9 (reproducibility), §10, Table A2 and Table A3, plus the Phase III line of the Fig. 1 text and §4.1.
  - The FAIL and INSUFFICIENT results are stated plainly, as the plan promised. They are framed as a failed replication with small models, not as evidence against the association.
- **D40 Post hoc context counts.** The truncation counts (176 truncated; 119 with no implementation text visible) and the 46-item breakdown come from `om_truncation_posthoc.py`, which is labelled post hoc. The sentence carries no inferential claim.
- **D41 Length.** The new text added about 130 words. Cuts:
  - the contamination paragraph in §6.4 was tightened, with no number dropped;
  - one sentence each in §3.3 (Herzig) and §6.6 (kind vs LLM guess), and in the threats paragraph on LLM labels and the §8.3 counter-example paragraph.
  - Body 13,998 words, by the D31 method.
- **D42 Independent review fixes (2026-12-05).** A fresh reviewer agent (it did not read the earlier reviews) found two mechanical errors:
  - **§8.3 counter-examples by contract style.** The text gave the counts as 5 of 34 "with annotations". The `annotations` label was counted alone, without the `jvm_annotation` and `jvm_annotations` variants, which `describe_items.py` already merges, so the text now reads 7 of 41. The three groups now add up to 27 of 145, matching §6.5.
  - **Table numbering.** Table 8 is now Table 7, because no Table 7 existed.
  
  Body 13,998 words by the D31 method.
- **D43 CONTAM results (2026-12-05).** The `[[PENDING-CONTAM]]` placeholders were filled from `open_models/contam_score_output.txt`, the single frozen run (CONTAM_DEVIATIONS CD2).
  - The changes are in §6.4, §3.6, the Phase III line and the Fig. 1 text, the Answer to RQ2, §9 (contamination), §10, Table A2 and Table A3, where an H-C4 row was added.
  - §6.4 and §9 were tightened to stay within length: the duplicated setup sentences were removed, and so were the median and range of the fix dates. Body 13,992 words.
- **D44 S6, the E15 TypeScript/Python sample (2026-12-05).** The results come from `08_experiments/E15_ecosystems/e15_score_output.txt` (one run after F6; `E15_RESULTS.md`).
  - **Where it appears.** A paragraph in §6.7 ("New ecosystems"), plus mentions in the RQ2 answer, the Phase III line and Fig. 1, §8 scope, §9.3, §10, the Abstract results, Table A1 and Table A3.
  - **How it is described.** S6 is not pooled with S1–S5. It is reported as a separate pre-registered sample, coded by one model family only, and with per-ecosystem tests that are INSUFFICIENT.
  - **Length.** Cuts offset it:
    - in §6.7, the S5 design details already given in §4;
    - in §6.6, the fine-label OR;
    - in §7, the sentence on the S3 drop of the abstaining LLM;
    - in the RQ3 answer, the single-repository swing;
    - in §8.1, the prevalence implication, as the independent review asked;
    - in §8.3, the open-coding sentence, shortened.
  - **Counts.** Body 13,990 words; abstract 299.
