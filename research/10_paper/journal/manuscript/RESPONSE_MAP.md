# RESPONSE_MAP: review points → manuscript `R1_emse.md`

Status: **Addressed** (evidence or change in the manuscript), **Partly** (some of the request done; rest stated as limitation or pending), **Pending** (pre-registered study running; placeholder in text), **Limitation** (not done; stated in §10 or §9.5), **Declined** (with reason).

## Review 1 (`REVIEW_1_claude.md`)

| Point | Request | Where | Status |
|---|---|---|---|
| R1-M1 | Human ground truth: 2 annotators, ~120 items, κ, association with human labels | §7.4 (design + `[[PENDING-HV]]`), Table 6, §10.1, Abstract | Pending |
| R1-M2.1 | Mechanical, extractable operationalisation of kind | §7.5 (end of "trivial textual baseline" paragraph), §9.4 (last paragraph), §11 future work | Limitation |
| R1-M2.2 | Simple baselines ("5xx/exception → IMPL", etc.) | §7.5 trivial error-mention baseline (macro-F1 0.42 vs 0.84) and no-mention stratum; contract specificity §6.5 | Partly (only error-mention baseline; no grouped-CV AUC) |
| R1-M2.3 | Discuss why not trivially true; why 1 in 5 deliberate fixed in code | §9.4, §9.3 | Addressed |
| R1-M3 | Mixed-effects model; RE meta-analysis with I²; effect sizes; multiplicity | §4.5, §6.3 Table 4 + Figure 2 spec (meta-analysis, MH, cluster bootstrap RD); §6.3 "Model-based check": planned GLMM degenerate (direction is fix-level), post-hoc penalised fix-level GLMM OR 103.8 [22.2, 485.5]; §10.3; §8.3 Holm | Addressed (GLMM reported as degenerate + penalised post-hoc model; meta-analysis stays primary) |
| R1-M4 | Selection bias; BOTH; rejection reasons; new ecosystem; prevalence | §7.5 Table 7 funnel, BOTH 184 vs 134, miner confidence; §9.5; §10.3 | Partly (no new ecosystem, no prevalence sample, BOTH not coded) |
| R1-M5 | End-to-end replay study | §10.3 "Static evidence only"; §9.1 recommendation explicitly not evaluated; §11 | Limitation |
| R1-M6 | Demote triage or build one strong method | Triage demoted to RQ4 with negative framing (§1.2, §8, §11); title changed to "What Predicts" | Addressed (demoted) |
| R1-M7 | Open-weight replication | §7.4 (`[[PENDING-OM]]`; deviation D1 disclosed: 14B/8B models below the pre-registered fallback tier), §10.2, §10.4 | Pending |
| R1-m1 | 3-phase design, overview figure, IDs to appendix | §4.1 + Figure 1 spec; Appendix A | Addressed |
| R1-m2 | Related work depth | §3.1–3.7 | Addressed (see NEW_REFERENCES for checks) |
| R1-m3 | Define acronyms (M1, M1F, R, HYB, SAME …) | §4.3, §7.2, §8.1–8.3 use descriptive names (LLM-abstain, LLM-forced, kind rule, hybrid, fallback; SAME defined in §7.2) | Addressed |
| R1-m4 | Items per repo / fix; acceptance statistics table | §4.2 (distribution), Table 1, Table 7 | Addressed |
| R1-m5 | Specificity: drop or model jointly | §6.5 demoted to weak secondary, not used further | Addressed (demoted; no joint model) |
| R1-m6 | Simpler abstract | Abstract (structured, one headline effect with CI) | Addressed |
| R1-m7 | "Never executed" as limitation | §10.3 | Addressed |

## Review 2 (`REVIEW_2_independent.md`)

### Major

| Point | Request | Where | Status |
|---|---|---|---|
| R2-M1.1 | Human coding study (≥ 2–3 annotators, ≥ 150 items, α/κ with CI) | §7.4 (120 items, 2 annotators, pre-registered); §10.1 | Pending (n = 120, not 150; 2 annotators) |
| R2-M1.2 | Human codes as primary analysis | §7.4 H-HV-2 placeholder; will move to §6 when available (DECISIONS D9) | Pending |
| R2-M1.3 | Human audit of miner (accepted and rejected) | §10.1, §10.3 | Limitation |
| R2-M1.4 | Relabel reliability as intra-model / inter-model | §4.4, Table 6, §9.2 | Addressed |
| R2-M1.5 | Worst-case UNCLEAR sensitivity | §10.1 (118/148 vs 6/74; 118/144 vs 6/78) | Addressed (post hoc) |
| R2-M1 (confidence evidence) | Low miner confidence on IMPL / accidental cell | §7.5 miner confidence strata | Addressed (post hoc) |
| R2-M2.1 | Observable-only propositions for all confirmatory items | §7.2 (S1, S2) + §7.3 (S3–S5, cue-free) | Addressed |
| R2-M2.2 | Mechanism-scrubbing ablation | §7.3 (banned causal/omission lexicon; cue share 3.8%) | Addressed (by re-description, not by rewriting miner text) |
| R2-M2.3 | Text-only direction classifier as leakage probe | §7.1 vocabulary stratification; §7.5 error-mention baseline | Partly (no trained classifier) |
| R2-M2.4 | Package ablations (code only, contract only, fix-agnostic selection) | §10.1 (package selection by miner named as residual threat) | Limitation |
| R2-M2.5 | Reframe as "intent recoverable from parent state"; tautology discussion | §2.2, §9.4 | Addressed |
| R2-M3 | Memorisation / contamination tests | §3.6, §7.4 "Memorisation probes", §10.2 (`[[PENDING-CONTAM]]`): pre-registered probes (direction without content, named vs anonymised, fix-subject recall) and post-release split (H-C4) | Pending (identifier obfuscation not planned; results will not transfer to proprietary coders) |
| R2-M4.1 | Funnel diagram per round | §7.5 Table 7 | Addressed (table, not PRISMA diagram) |
| R2-M4.2 | Human audit of rejected/deferred | §10.3 | Limitation |
| R2-M4.3 | Cue-free sampling arm / prevalence | §7.5, §9.1, §10.3 | Limitation |
| R2-M4.4 | BOTH as third outcome / code the 184 BOTH | §7.5 (reframed in revision 1: the 184 are `BOTH_CHANGED_TO_NEW_BEHAVIOUR` rejections, mostly new behaviour, not shown to be mismatch repairs; a both-sided repair was accepted), §9.5, §10.3 | Limitation (kind coding of the 184 planned) |
| R2-M4.5 | Remove prevalence-style statements | §9.1 ("We do not claim that this proportion holds in general"); abstract no longer has "stop assuming"; conclusion softened | Addressed |
| R2-M5.1 | Single primary model on disjoint items | §4.5, §6.3 (meta-analysis + within-sample repository bootstrap as primary; planned item-level GLMM degenerate; penalised fix-level GLMM with repository intercept across samples, post hoc); §10.3 (13 repositories shared across S1–S4 disclosed) | Addressed (with the degeneracy reported) |
| R2-M5.2 | RE meta-analysis, forest plot of disjoint samples | §6.3 Table 4, Figure 2 spec | Addressed |
| R2-M5.3 | Separate new data from re-codings; remove "third sample" wording | §4.5 "Overlap"; §6.2; Table 3 uses only disjoint samples | Addressed |
| R2-M5.4 | Holm for triage | §8.3 | Addressed (post hoc) |
| R2-M5.5 | Selective-prediction metrics (risk–coverage, AURC) | §4.5, §10.4 (coverage and decided accuracy reported; no AURC) | Partly |
| R2-M5 (one-sided, thresholds) | Two-sided CIs primary; inconsistent minimum sizes | §4.5, §10.4, Table A2 | Addressed (disclosed) |
| R2-M6.1 | End-to-end pipeline evaluation | §10.3, §11 | Limitation |
| R2-M6.2 | Baselines (heuristic, text classifier, open LLM, human expert) | §7.5 heuristic; open LLM pending; others not done | Partly |
| R2-M6.3 | Developer triage study | §9.1, §11 | Limitation |
| R2-M6.4 | Cost model of misrouting | §1 (asymmetry described qualitatively) | Limitation (not quantified) |
| R2-M6 (title) | Title over-promises | Title "What Predicts Which Side …" | Addressed |
| R2-M7 | Dynamic validation | §10.3, §11 | Limitation |
| R2-M8 | External validity; stratify by contract style | §7.5 contract style (post hoc); §9.5; §10.3 | Partly (stratified; no new ecosystems) |
| R2-M9.1–2 | Related work: test-vs-code, comment-vs-code, API docs, API evolution, LLM-as-annotator; novelty statement | §3.2–3.5, §3.8 | Addressed |
| R2-M9.3 | All references verified from full text | NEW_REFERENCES.md (metadata verified; content claims flagged) | Partly |
| R2-M9.4 | Companion-study overlap statement | §3.2, §12 | Addressed |
| R2-M10.1 | Open-weight replication with repeated runs | §7.4, §10.4 | Pending (repeated runs not in OM plan) |
| R2-M10.2 | Non-agentic condition | OM plan is non-agentic (§7.4) | Pending |
| R2-M10.3 | Deposit archive with DOI | §12 `[[ARCHIVE-DOI]]` | Pending (author action) |
| R2-M10.4 | Redacted transcripts / attestation | §12 (withheld transcripts stated) | Limitation |
| R2-M10.5 | Decision log human vs LLM | §10.2 "Decisions taken by LLM agents"; §12 | Addressed |
| R2-M11 | RQ1/RQ2 under-specified; restructure; describe codebook | §5 (setup, noise floor, denominators), §8.1 (codebook described), Appendix A | Addressed (prompts themselves are in the archive, not the appendix) |

### Minor (selected; all 32 checked)

| # | Where / action |
|---|---|
| 1 | Title changed |
| 2 | Draft markers removed |
| 3 | S1 exact p (4 × 10⁻⁶); pooled p = 4.2 × 10⁻¹⁶ removed |
| 4 | "15 of 20 new repositories" (§7.6, Fig. 1) |
| 5 | Normative claim softened (§9.1, §11) |
| 6 | RESTifAI keyed; "TOSEM study" dropped; FDRRestTest still unkeyed (NEW_REFERENCES) |
| 7 | 25 vs 18 explained (§4.1, Appendix A) |
| 8 | Per-sample κ table (Table 6) |
| 9 | "85 new items" removed (§8.2 says S1 + S2) |
| 10 | Cue lexicon: examples only (§4.2); full lexicon and per-cue counts not reported → Limitation |
| 11 | Package-size distribution by direction → Limitation (not computed) |
| 12 | Model snapshots: product names only (§4.3, §10.4) |
| 13 | Scorer modification stated (§4.3) |
| 14 | Thresholds table (Table A2) |
| 15–16 | Noise floor rule and denominators (§5) |
| 17 | Labeller columns explained (Table 8 caption; §8.1) |
| 18 | Risk differences reported (Table 4, Table 5) |
| 19 | Forest plot of disjoint samples (Figure 2 spec) |
| 20 | Counter-example case analysis (§9.3; qualitative only by mismatch type) |
| 21 | NONE-counted miss-rate figure added (§7.2) |
| 22 | Fallback non-replication stated in §8.2 |
| 23 | Item-level label for 0.88 precision; cluster interval for pooled RD (Table 4) |
| 24 | Specificity labelled partly exploratory (§6.5 heading) |
| 25 | Legitimised-bug repairs not quantified → Limitation (§10.1) |
| 26 | 20-item author spot-check replaced by pre-registered HV study |
| 27 | Preview beyond prefix quantified for S2 only (§10.2); other stages → Limitation |
| 28 | CC BY-NC excerpts: kept, licence-gated (§12); sensitivity without them not computed → open (DECISIONS) |
| 29 | Byte-for-byte outputs described generically; list and DOI pending |
| 30 | AI disclosure names models and LLM design decisions (§12, §10.2) |
| 31 | Prose, running example (§2.3), standard threats taxonomy (§10) |
| 32 | Overview table replaced by phase description; "pre-registered" separated from verdicts (Appendix A) |

### Suggested studies S1–S10 (Review 2 §5)

| Study | Status in manuscript |
|---|---|
| S1 hierarchical re-analysis | Partly (meta-analysis + bootstrap done; GLMM pending) |
| S2 leakage ablations | Partly (a, b done via E14; c, d not done) |
| S3 human validation | Pending |
| S4 open-weight + contamination | Pending (contamination split only if cut-offs documented) |
| S5 dynamic end-to-end | Limitation |
| S6 multi-language corpus | Limitation |
| S7 prospective study | Not mentioned → consider adding to §11 future work |
| S8 maintainer survey | §9.3 future work |
| S9 developer triage study | §9.1, §11 future work |
| S10 baselines and ablations | Partly (error-mention baseline only) |

## Revision 1: independent audit (`AUDIT_P03.md`)

All 35 non-OK audit items (8 ERROR, 6 UNSUPPORTED-WORDING, 17 MINOR, 4 UNVERIFIABLE) and 3 OK rows with suggestions are answered item by item in `DECISIONS.md`, section "Audit responses". Changes that also touch review points:
- R2-M2.1 / R2-M5.3: the per-sample status of the blind re-descriptions is now explicit (only S5 passed alone; S1+S2 and S3–S5 passed pooled; cue-free only S3–S5). Abstract, C3, §7.6, §9.4, §10.1, §11.
- R2-M5 (pre-registration status): S2 has no per-sample pre-registered test (§4.1, Table 3, §6.2, §10.4, §11, Table A2). Cluster tests: primary criterion in S4, S5 and the cross-family re-coding; S3 cluster table post hoc (§4.5, Table 3).
- R2-M4: funnel units corrected (decision rows vs candidates; first S1 round without reason codes), Table 7.
- R2-M9 / minor 28: licence statement for the two CC BY-NC items (§12).


## Revision 2: Review 3 (`REVIEW_3_P05.md`)

Section numbers are those of revision 2 (old §5 → Appendix B; §6–§12 → §5–§11; old §6.5 → Appendix C; old Table 7 → Table D1). RQs renumbered: old RQ2/RQ3/RQ4 → RQ1/RQ2/RQ3; old RQ1 (pilot) → Appendix B. "Not done" items are explained in `DECISIONS.md`, "Review 3 responses".

### Major concerns

| ID | Concern | Response | Where |
|---|---|---|---|
| R3-M1.1 | Package coverage of fix-touched files by direction × kind | Done (post hoc, `coverage.py`): IMPL DELIB 27/27, ACCID 67/68; sizes similar | §6.5 "The miner's choice of package files", §9.1 |
| R3-M1.2 | Rebuild packages mechanically and re-run | Not done (needs new LLM runs); stated as the only way to close the path | §6.5, §9.1; DECISIONS R3 table |
| R3-M1.3 | State the threat in §4.3 | Done | §4.3 "Packages" |
| R3-M2.1–2 | Kind within an a priori divergence-type taxonomy | Done (post hoc): MH OR 48.7 [16.7, 141.7]; log-loss gain 0.23 [0.12, 0.34]; disclosure that the taxonomy is not fully blind | §6.6, §5.4 |
| R3-M2.3 | Kind × direction conditional on LLM-forced | Done: not demonstrable (9 items, one fix); reframed kind as explaining what the LLM guess tracks | §6.6, abstract, C4, §7 answer, §8.4, §10 |
| R3-M3.1 | Mechanical check of direction keys | Done: 140 agree / 40 ambiguous / 0 contradict (180 items) | §6.5, §9.1, C3 |
| R3-M3.2 | Human audit of keys and acceptance | Partly: 40 undecided items planned for a hunk-level or human check with HV; acceptance audit not done | §9.1, §9.3 |
| R3-M3.3 | Code 40 BOTH_CHANGED rejections | Not done; still planned | §6.5, §9.3 |
| R3-M4.1 | Repository bootstrap pooled across samples as primary | Done: RD 0.733 [0.611, 0.840]; fix level 0.699 [0.567, 0.812] | abstract, §4.5, Table 4, §5 answer, §10 |
| R3-M4.2 | Sparse-data method; promote penalised model | Partly: DL demoted to secondary; MH-by-sample shown via pooled bootstrap in INC; penalised model kept as check (disputed, see DECISIONS) | §5.3 |
| R3-M4.3 | Drop I² from abstract | Done (also dropped from §10) | abstract, §5.3, §10 |
| R3-M4.4 | RD first, OR second | Done | Table 4, §5.3, abstract |
| R3-M5.1 | Accidental arm nearly definitional; say so in §1 and §9.4 | Done | §1.1, §5.4, §8.4, abstract, §10 |
| R3-M5.2 | Systematic qualitative analysis of 33 counter-examples | Partly: descriptive analysis by type, contract style, repository, Claude disagreement, miner confidence (`counterexamples.csv`); human open coding not done, named as next step | §8.3, §10 |
| R3-M5.3 | Reconsider title | Done: "Spec or Bug? Divergence Kind and the Side Developers Repair When a REST API and Its Contract Disagree" | title |
| R3-M6.1 | Report fix-date distribution and S-post size | Done: 81/222 items, 53 fixes, 24 repos after 2024-09-19; median 2023-03-30; no result | §6.4, §9.2 |
| R3-M6.2 | Make GPT kinds on S-post prominent | Done (to be reported with equal prominence; caveat on unrecorded cut-offs) | §6.4, §9.2 |
| R3-M6.3 | Probes against proprietary models | Not done (no frozen design; owner decision) | DECISIONS R3 table |
| R3-M6.4 | Contamination also for blind writers | Done | §9.2 |
| R3-M7.1 | Frame OM as reproducibility artefact / lower bound | Done | §6.4, §10 |
| R3-M7.2 | Truncation and parse failures prominently | Done (placeholder extended) | §6.4 |
| R3-M7.3 | Run 32B tier | Not possible on current hardware; owner decision | DECISIONS R3 table |
| R3-M7.4 | §11 must not say OM "completes" the evidence | Done | §10 |
| R3-M8.1 | Cue-free human arm | Written as planned amendment, pending approval (`[[PENDING-HV-AMEND]]`) | §6.4 |
| R3-M8.2 | Hypothesis-blind adjudicator; annotator-wise analyses | Written as planned amendment, pending approval | §6.4 |
| R3-M8.3 | κ CI lower bound; AC1 | Not in text; forwarded to supervisor as a possible addition to the amendment | DECISIONS R3 table |
| R3-M8.4 | Plan drafted by supervisor | Already disclosed; amendments added to the list | §9.2 |
| R3-M8.5 | Recruitment, training, ethics | Still `[[AUTHORS: …]]` in §11 | §11 |

### Minor concerns

| ID | Response | Where |
|---|---|---|
| R3-m1 | Done: all reviewer references removed ("two independent reviews", "Reviewer 1 suggested", "Reviewers of an earlier version", "a reviewer also suggested") | §1.1, §6.5, §8.4, §9.2 |
| R3-m2 | Done: §1.4 removed; one sentence in §11 ("the cover letter lists the differences") | §1.4 (now Structure), §11 |
| R3-m3 | Partly: abstract reworked (I², MH OR, triage details removed; RD with CI; one robustness sentence). HV placeholder kept until HV completes | abstract |
| R3-m4 | Done: uncited FDRRestTest, drift-tool and test-amplification sentences removed; RESTifAI kept with its arXiv key | §3.4 |
| R3-m5 | Not done (cue rank not in `items.csv`) | DECISIONS |
| R3-m6 | Placeholder `[[DATES-OF-USE]]` (git log needed; not run by us) | §4.3 |
| R3-m7 | Done: BOTH paragraph is a footnote | §4.4 |
| R3-m8 | Done: every PASS had ≥ 10 items per arm | §4.5 |
| R3-m9 | Done: noise-floor dependence on replicates; 27% "indicative only" | Appendix B, §1 |
| R3-m10 | Done: pooled LOO RD range 0.719–0.756 | §5.2 |
| R3-m11 | Done: "non-identifiable", number dropped | §5.3 |
| R3-m12 | Done: specificity → Appendix C | Appendix C |
| R3-m13 | Partly: the three lists are explained (different purposes, all frozen in scripts); not unified because two are frozen instruments | §6.1 |
| R3-m14 | Done: SAME by kind 49/84 vs 26/50 | §6.3 |
| R3-m15 | Partly: matcher agreement on DIFFERENT (54/54); no examples (length) | §6.3 |
| R3-m16 | Done: "Other" broken down | Table D1 |
| R3-m17 | Partly: two decimals throughout; coverage in pooled row; verdicts pointed to Table A3; decided accuracy not added | Table 8 |
| R3-m18 | Partly: cluster basis (2 of 21) in Table 8 row and §7.1 | Table 8, §7.1 |
| R3-m19 | Done: "in our cue-ranked confirmatory samples" | §8.1 |
| R3-m20 | Placeholder `[[AUTHORS: confirm deposit of the git history …]]` | §11 |
| R3-m21 | Done: optional stopping named; α/2 bound (more conservative than Pocock) still passes | §9.2 |
| R3-m22 | Done: items per sample from shared repositories | §9.3 |
| R3-m23 | Done: archive lists SHA, dates, subject, changed files; full diffs `[[AUTHORS: …]]` | §11 |
| R3-m24 | Baltes2026 verified in revision 0 (Crossref); arXiv2607_12101 and arXiv2609_27806 not re-verified in this round (flagged) | DECISIONS |

### Section 5 and 6 suggestions (presentation)

| Suggestion | Response |
|---|---|
| §5.1 incremental validity and pooled bootstrap | Done (§6.6, Table 4) |
| §5.2 direction keys and package coverage | Done (§6.5) |
| §5.3 HV amendments | Written as pending approval (§6.4) |
| Cut ~2,000 words | Done: body (Introduction to Declarations) 14,299 → 13,993 words after adding ~1,500 words of new material; RQ1 → one paragraph in §1 + Appendix B; §1.4 removed; §6.5 → Appendix C; §8.1–8.2 → one paragraph (§7.1); Table 7 → Appendix D |
| Merge §4.2 and §7.5 | Partly: funnel table moved to Appendix D; text kept in §6.5 |
| Evidence-status table | Not done (length); Tables A2–A3 remain |
| Figures: forest plot, PRISMA funnel, mosaic, pipeline diagram | Figure 2 spec revised (RD panel + OR panel); others not added (still specifications only) |
| Figure 1 compact | Done |
| Table 4 split | Done differently: 6 columns, RD first; τ², Q, MH to text |
| Table 6 restructure | Not done |
| Table 1 D/A/U duplicates Table 3 | Kept (convenience) |
| Tables A1–A3 to supplementary | Kept as appendix; the decision is the editor's |


## Revision 3: citation check (`REFCHECK_P09.md`) and HV amendment 1

| ID | Point | Response | Where |
|---|---|---|---|
| RC-1 | Tan2012 WRONG | Fixed. The tool leaves the side to developers; 1 of 5 confirmed inconsistencies was fixed in code, 4 in the comment | §3.3 |
| RC-2 | Barr2015 WRONG (schema violations) | Fixed. 5xx is an implicit oracle, schema checks a specified oracle | §3.1 |
| RC-3 | P004 99% figure | Fixed in both places; it is a side analysis | §1, §3.1 |
| RC-4 | RESTler oracle | Fixed. RESTler is removed from the contract-check list | §1 |
| RC-5 | EvoMaster black-box | Fixed; Arcuri2021 added | §1, §3.1 |
| RC-6 | Di Lauro | Fixed; DiLauro2022 added | §3.2 |
| RC-7 | Respector | Fixed (exact counts) | §3.2 |
| RC-8 | P001 counts and open challenge | Fixed | §1 |
| RC-9 | Ahmed2025, Anvik2006, Cochran's Q, Baltes2026 | Fixed | §3.3, §3.5, §5.3, References |
| RC-(b) | Expected related work | Added RBCTest, LogiAgent, LlamaRestTest, AutoRestTest, LRASGen, C4RLLaMA, Bavaresco2025 | §3.1–§3.5 |
| HV-A1 | Amendment 1 (approved) | The "pending approval" text is replaced. The 24-item cue-free arm is described (descriptive). Adjudication is by joint discussion between the two annotators, who know the hypothesis (a limitation); per-annotator H-HV-2 analyses are the mitigation. This resolves R3-M8.1 and R3-M8.2 (M8.2 only partly: the adjudication is not hypothesis-blind) | §6.4, §9.1, §9.2, Figure 1 |
| P08 | Stray code fence | Removed | §4.1 |

The Review 3 rows R3-M8.1 and R3-M8.2 above read "pending approval". They are now superseded by HV-A1.
