# Review 3 (P05): "Spec or Bug? What Predicts Which Side Developers Repair When a REST API and Its Contract Disagree"

Reviewer for *Empirical Software Engineering*. Reviewed: `R1_emse.md` (rev1, with `[[PENDING-…]]` placeholders). The design of the pending studies is judged from `HV_PLAN.md`, `OM_PLAN.md`, `OM_DEVIATIONS.md` and `CONTAM_PLAN.md`. I checked selected claims against `10_paper/journal/analysis/` (`items.csv`, `reanalysis_output.txt`) and the S5 results (`08_experiments/E13_newrepos/E13_RESULTS.md`). I did not read the earlier reviews, the audit, the response map or the decision log.

---

## 1 Summary

The paper asks which artifact developers change when a REST implementation and its OpenAPI contract disagree. It proposes that the *kind* of the divergence explains the choice. A divergence is *deliberate* if the behaviour comes from code written to produce it and *accidental* if it comes from an omission, and the kind is judged from the parent state only. An LLM miner (GPT family) extracted 223 single-sided divergence items from 149 contract-alignment fixes in 36 Java/Kotlin/Go repositories, in five disjoint samples mined after the hypothesis was frozen. Pairs of blind LLM coders then assigned kinds. Across samples, 118/145 deliberate divergences were repaired in the contract against 6/74 accidental ones (random-effects OR 40, cluster-bootstrap risk difference 0.73). The pre-registered per-sample tests all pass. The result survives a second model family and two direction-blind re-descriptions (the second also cue-free, on S3–S5), and it is not explained by server-error vocabulary, miner confidence or contract style. As a triage rule, kind does not beat a forced-choice LLM. A fuzzing pilot (RQ1) motivates the problem. Human validation, an open-weight replication and a memorisation study are pre-registered and still pending. The protocol (hash-frozen plans, disclosed amendments, role separation) is unusually careful for LLM-coded SE research.

## 2 Recommendation

- **If the pending studies come out as pre-registered PASS: major revision.** My leaning is positive. The main finding is consistent and the leakage controls are better than in most LLM-annotation papers. However, four problems remain that the pending studies do not address: (a) the implementation files were selected by the miner, who knew the direction; (b) the paper does not test whether kind adds anything beyond a simple divergence-type baseline or beyond the LLM's own guess of the direction; (c) the direction keys and the acceptance decisions have no human or mechanical audit; (d) the pooled statistics do not account for repositories that appear in several samples. Almost all of this can be fixed with existing data. If it is fixed well, a second round could end in minor revision or acceptance.
- **If they FAIL, the verdict depends on which study fails:**
  - **H-HV-1 or H-HV-2 fails (humans cannot code kind reliably, or human kinds do not predict direction): reject in its current form.** The paper's construct would then be something LLMs agree on but humans cannot reproduce. Its claims about "what developers do", and the recommendation to tool builders, would lose their basis. What remains (the corpus, the leakage-control design, the negative triage result) could be a smaller methods paper.
  - **H-HV-1 passes but H-HV-3 fails (humans agree with each other but not with the GPT coders), while H-HV-2 passes: major revision**, with the human kinds as the primary measure and the LLM results recast as secondary.
  - **H-OM-1 or H-OM-2 fails with the 8B/14B models: little change (still major revision).** As designed, this study is underpowered as a test of the claim (Major 7). A FAIL must still be reported plainly, as a failed replication with small models.
  - **CONTAM finds a contamination signal and H-C4 passes: no change. H-C4 FAIL: major revision with an explicit limitation. H-C4 INSUFFICIENT (likely, see Major 6): no change in the verdict**, but the contamination question stays open for the coders who produced the main result.

## 3 Major concerns

### M1. The miner, who knew the direction, chose which implementation files go into each package
- **Problem.** Every package holds "at most 8 implementation files" chosen by the miner, who knew how the fix went. The blind writers of §7.2–7.3 and all coders read these same packages. §10.1 mentions this in one sentence, but it is a direct leakage path that none of the controls touches. For an IMPL fix, a miner who knows the fix is likely to include the file the fix later changed, where the omission is visible. For a SPEC fix, it is likely to include the file with the guard or explicit status. Either choice makes the "right" kind easier to see. The proposition-only κ = 1.000 in S1 shows that the miner's text alone determines kind. The cue-free re-description removes the miner's text, but it does not remove the miner's choice of files.
- **Why it matters.** Without a check, the paper's strongest robustness claim ("not an artefact of the measurement") has a gap that sits exactly where reviewers will look.
- **Resolution.**
  1. *Existing data, cheap:* for each item, report whether the package contains (i) the files the fix changed and (ii) the handler file of the operation, separately for SPEC and IMPL items and for each kind. If coverage of fix-touched files is similar across directions and kinds, the concern largely goes away.
  2. *Stronger:* rebuild packages for a subsample, or for all of S5, with a mechanical rule that ignores the fix (for example: the contract excerpt, the controller or handler resolved from the route, and files reachable within one or two call edges). Then re-run the blind writer and coders, or at least the coders. This needs new LLM runs, but the pipeline exists.
  3. In either case, state the threat in §4.3, not only in §10.1.

### M2. The paper does not show that kind adds anything beyond the type of divergence or the LLM's own guess of the direction
- **Problem.** The only trivial baseline tested is an error-mention rule that applies to 19 of 223 items. That is a straw man. Stronger, obvious baselines exist in the data:
  - *Divergence type.* The miner's free-text `mismatch_type` in `items.csv` (67 ad hoc categories) predicts direction with a leave-one-out majority-class accuracy of **0.79**, against **0.85** for the kind rule. Some types are almost perfectly sorted: `schema`, `response_enum`, `route`, `security_scope` and `required_query_parameter` are all SPEC; `resource_scope` and `request_body` are all IMPL. Part of the kind effect may be an effect of *where* the divergence is (request validation versus response schema versus scoping), which a tool can observe mechanically.
  - *The LLM's direction guess.* On S4 the kind rule and the forced-choice LLM made identical predictions on all 36 items. On S5 they disagreed on only 7 of 61 items, and all 7 went to the LLM. Kind may simply be the same "what looks intended" judgement that a forced-choice LLM makes, expressed through a different prompt. In that case the association is "LLMs can partly guess the repair direction", which is RQ4, not a separate explanatory construct.
- **Why it matters.** The paper's contribution is framed as *explanation* (§9.4, §11). An explanatory variable must carry information that the simpler alternatives do not.
- **Resolution (existing data).**
  1. Define a coarse divergence taxonomy *a priori* from the proposition template, not from the miner's labels. For example: request acceptance/validation, request parameter or location, response status, response body/schema, auth/scope, route/method. Code it mechanically or with a blind coder.
  2. Report direction by type, and the kind effect *within* type (a Mantel–Haenszel OR stratified by type, or a fix-level penalised model with type as a covariate). Among types with enough items, the kind effect is still visible, for example `response_body` (deliberate 13 SPEC/2 IMPL; accidental 2/4) and `response_status` (deliberate 6/4; accidental 0/4). That suggests the effect will survive, which strengthens the paper.
  3. On S3–S5, where forced-choice labels exist, report the kind × direction table *conditional on the LLM-forced prediction*, together with the agreement between the kind rule and LLM-forced. If kind has no association within either LLM-forced stratum, say so: kind then explains *why* the LLM is right, not something the LLM misses. That is a weaker but honest framing.

### M3. The direction keys and the acceptance decisions were produced by the LLM miner, with no human or mechanical audit
- **Problem.** The outcome variable (SPEC/IMPL) and the inclusion decision ("resolves a pre-existing mismatch") both come from the GPT miner. The human validation covers only kind. §7.5 shows that the miner was less confident about IMPL keys (67% at confidence 2).
- **Why it matters.** A classification error in the outcome is the most basic threat in an empirical study, and EMSE reviewers will expect it to be checked.
- **Resolution (mostly existing data, cheap).**
  1. *Mechanical check:* the direction definition (SPEC = only the contract surface changed) can be verified from each fix commit's diff, by classifying changed files or hunks as contract surface or behaviour surface. For code-first items, an annotation-only hunk counts as contract. Report the agreement with the miner's key and list the disagreements.
  2. *Human audit:* have one human audit the direction key and the "pre-existing mismatch" decision on a random sample, for example the 120 HV items after the HV annotation is frozen, or 50 items.
  3. Have a human code a random sample of the 184 `BOTH_CHANGED_TO_NEW_BEHAVIOUR` rejections (for example 40) for whether they repaired a pre-existing mismatch. §7.5 already states that this is planned; it is the cheapest way to bound the selection threat that §7.6 calls one of the two "largest unresolved threats".

### M4. The pooled statistics treat the same repository as independent in different samples
- **Problem.** 13 of the 36 repositories occur in more than one of S1–S4. The meta-analysis treats samples as independent, and the bootstrap resamples repositories *within* samples. Both intervals are therefore too narrow by an unknown amount. In addition, DerSimonian–Laird on Haldane-corrected log ORs with zero cells is known to be biased with sparse 2 × 2 tables. Reporting "I² = 0%, τ² = 0" from five sparse tables invites the reply that heterogeneity simply could not be detected (which the text concedes).
- **Why it matters.** Table 4 and the abstract carry these numbers as the headline summary.
- **Resolution (existing data, cheap).**
  1. Make the primary interval a **repository-level bootstrap pooled across samples**: resample the 36 repositories, keeping each repository's items from all samples, and stratify by sample only if needed.
  2. Replace or complement DerSimonian–Laird with a sparse-data method: a Mantel–Haenszel risk difference with a cluster-robust variance, or a one-stage fix-level penalised model with a repository intercept (already done; promote it from "check" to co-primary).
  3. Drop I² from the abstract.
  4. Report the risk difference first and the OR second throughout. The OR of 40 [15, 109] is driven by a cell of 6.

### M5. Construct validity: how far is "accidental → IMPL" true by definition?
- **Problem.** ACCIDENTAL is defined as "a side effect of an omission or oversight": an unhandled exception, a missing branch, an unset header. That a developer who fixes an *oversight* in the implementation changes the implementation is close to a definitional consequence. The informative part of the result is the deliberate arm: 81% SPEC, with the 19% exceptions. §9.4 argues against tautology mainly with "the coder never sees the fix", which addresses outcome leakage but not definitional overlap.
- **Why it matters.** This determines how the contribution is perceived ("LLMs can recognise bugs, and bugs get fixed in code").
- **Resolution (text plus existing data).**
  1. State plainly in §1 and §9.4 that the accidental arm is expected almost by construction, and that the empirical content lies in (a) the deliberate arm's 0.81, (b) the fact that kind can be judged blind from the parent state, and (c) the exceptions.
  2. Re-weight §9.3: the 27 deliberate → IMPL items and the 6 accidental → SPEC items deserve a systematic qualitative analysis (open coding of the fix and commit messages, by a human), not two paragraphs of "plausible readings". This is existing data and would add genuine insight into *when* intent loses to the contract.
  3. Reconsider the title. "What predicts" promises more than one binary predictor that does not beat an LLM.

### M6. The contamination design tests the wrong models for the main result, and its primary test may be underpowered
- **Problem.**
  - CONTAM probes the *open* models (Qwen2.5-14B, Llama-3.1-8B). The main result rests on GPT-family coders (and Claude), whose snapshots and cut-offs were not recorded and whose training very likely post-dates almost every fix in the corpus.
  - H-C4 tests the association on post-release fixes, but with the *open-model kinds*. It therefore says nothing about whether the GPT kinds were influenced by memorisation.
  - The number of fixes committed after the latest release among the models involved (late 2024 by the plan's table) is not reported in the plan. If most mined fixes are older, H-C4 will be INSUFFICIENT.
- **Why it matters.** It is a plausible threat for public repositories. The current design can at best show "small open models do not recall", which the plan itself says does not transfer.
- **Resolution.**
  1. Report the fix-date distribution now (existing data: fix SHAs are in `items.csv`) and the expected size of S-post.
  2. Make the planned secondary analysis (GPT kinds on S-post) prominent. It is the only date-based check that touches the coders who produced the main result.
  3. Run the same cheap probes that need no content (`dir_bare`, and named-minus-anonymised) against the proprietary models that are still accessible. These are short requests and need no new design.
  4. Since the blind writers in §7.3 also see the packages, state that contamination cannot be ruled out for them either.

### M7. The open-weight replication cannot fail informatively
- **Problem.** Deviation D1 replaces the 70B and 32B pairs with a 4-bit 14B model and an 8B model, and pre-states that a FAIL "may reflect model capacity". A PASS would be counted as support and a FAIL explained away, so the study cannot disconfirm anything. The task text was written for agentic coders that browse the package and cite `file:line`; a single-context, truncated run is a different instrument. H-OM-2 also uses a lenient bar (κ ≥ 0.60).
- **Why it matters.** The main value of this study is a re-runnable instrument. It should be framed as that, not as a replication that "completes the evidence" (§11).
- **Resolution.**
  1. Present OM as a reproducibility artefact and a lower bound.
  2. Report truncation counts and parse failures prominently.
  3. If at all possible, run the 32B tier (the faculty PC mentioned in D1, or a single rented A100 for a few hours) before submission. That turns it back into a test.
  4. Whatever the verdict, keep §11 from listing it among evidence that "completes" the picture.

### M8. The human validation has gaps that are cheap to close now, before annotation starts
- **Problem.**
  1. Annotators read the miner's (direction-aware) propositions, so HV cannot validate the cue-free pathway.
  2. The adjudicator ("a third person or joint discussion") is unspecified. If it is an author, they know the hypothesis.
  3. H-HV-1 and H-HV-3 use a point-estimate threshold of 0.60, with no requirement on the CI's lower bound.
  4. The plan was drafted by the LLM supervisor that had access to the keys (disclosed). That is acceptable, but it makes the human part of the evidence more important.
  5. Recruitment, training, compensation and ethics are not described (the placeholder in §12).
- **Resolution (plan amendment before data, existing materials).**
  1. Add a pre-registered *secondary* HV arm in which the same annotators code the E14 writer propositions for the S3–S5 SAME items in the HV sample (or a separate set of 40 items). This gives a human, cue-free, direction-blind test.
  2. Require a hypothesis-blind adjudicator, and pre-register the analyses for annotator A alone and B alone, so the result does not depend on adjudication.
  3. Report the κ CI lower bound and a prevalence- and bias-adjusted κ or Gwet's AC1, since kinds are about 2:1 unbalanced.
  4. Document the annotators' background and how they were trained.

## 4 Minor concerns

1. **§1.1, §7.5 and §9.4:** remove references to "two independent reviews of an earlier version" and "Reviewer 1 suggested". That material belongs in the cover letter or response, not in the article.
2. **§1.4:** "What is new in this journal version" describes an *unpublished* manuscript. For EMSE this section is unnecessary; move it to the cover letter and keep one sentence in §12.
3. **Abstract:** too dense with numbers. Drop I², the MH OR and the triage clause details; keep the RD with its CI and one robustness sentence. "Human validation is pending" must disappear before submission. The paper should not be submitted with placeholders.
4. **§3.4:** FDRRestTest and the "practitioner drift tools" have no citations. RESTifAI has only an arXiv key.
5. **§4.2:** the correction-cue list includes `fix` and `correct`, which are very broad. Report how ranking by cue strength shifts the SPEC/IMPL mix (for example, the direction share by cue rank tercile in S5). This is existing data.
6. **§4.3:** "gpt-6.1-sol, high reasoning effort" and "Claude Sonnet" without a version are not sufficient under the Baltes et al. guidelines you cite. Give dates of use for each study at least (from the git log), so readers can bound which model versions were used.
7. **§4.4:** the paragraph on the single BOTH item is longer than its importance warrants; move it to a footnote.
8. **§4.5:** minimum arm sizes differ between plans (5, 8 and 10). This is disclosed, but report in one sentence that every PASS would also pass at a minimum of 8. If that is false for any test, say which.
9. **§5 (RQ1):** the noise-floor criterion (a count above the maximum over baseline replicates) depends on the number of replicates. State it. "Supervisor adjudicated … one relabel delegated to an LLM agent … 11 labels applied by rule" makes the 27% BOTH figure weak; present it as indicative only.
10. **§6.2:** the leave-one-repository-out analysis gives only the largest p. Give the range of the RD as well.
11. **§6.3:** "fix-cluster SD ≈ 49 on the logit scale" is an artefact of separation and is not interpretable. Say "non-identifiable" and drop the number.
12. **§6.5:** the specificity analysis is weak and partly redundant, as you say. Move it to an appendix.
13. **§7.1:** cue counting uses a different lexicon from the §7.3 banned list and the §7.5 error list. Use one documented lexicon, or explain why they differ.
14. **§7.3:** report the SAME rate *by original kind*, not only by direction. If the blind writer finds deliberate divergences more readily (the S1 hint in §7.2), the SAME filter changes the kind mix even though it does not select by direction.
15. **§7.3, "elicitation property":** 39% DIFFERENT is interesting, but the matcher was an LLM. Give a few examples and the matchers' agreement on the DIFFERENT category specifically.
16. **§7.5:** Table 7's "Other" column (1,532) is as large as the main reasons; break it down.
17. **§8:** Table 8 mixes two and three decimals and one versus two labellers. Harmonise. Add coverage and decided accuracy to the table instead of the prose.
18. **§8.2:** the S3 "fallback" result depends on one repository with 10 items from 2 fixes. Report the cluster-level comparison in the table, not only the item-level p.
19. **§9.1:** "124 of 222 repaired in the contract" invites a prevalence reading despite the caveat. Phrase it as "in our cue-ranked sample".
20. **§10.2:** to make the hash-freezing verifiable by others, deposit the git history (Software Heritage or Zenodo) or publish OSF timestamps of the freeze manifests. Otherwise the timing claims rest on a repository that the authors control.
21. **§10.2:** the "single further look" after an INSUFFICIENT verdict is optional stopping. Name it as such and give the result with an alpha-spending adjustment (for example Pocock), which will still pass.
22. **§10.3:** "13 repositories appear in more than one of S1–S4": state how many items each sample shares with the others at repository level.
23. **§12, data availability:** state whether the archive will include the full-text fix diffs or only the SHAs. Reviewers will need to verify M3.
24. **References:** check that Baltes2026 (EMSE 32(2)) and arXiv2607_12101 and arXiv2609_27806 resolve. Several arXiv-only keys are cited as primary evidence in §3.

## 5 The three things that most increase acceptance probability per unit of effort

1. **Incremental-validity analyses from existing data (M2, plus M4).** Add the kind effect within an a priori divergence-type taxonomy, the kind × direction table conditional on the forced-choice LLM, and a repository bootstrap pooled across samples. This is a few hours of scripting on `items.csv` and the triage label files, and it answers the most predictable reviewer objection: "is kind more than an obvious type, or more than the LLM's guess?"
2. **Mechanical verification of the direction keys and a package-coverage check (M3.1, M1.1).** Classify each fix diff into contract and behaviour surfaces, and report whether the fix-touched files are in the packages, by direction and kind. Both use the fix SHAs already in the archive and close two leakage or measurement gaps with little effort.
3. **Two amendments to the HV plan before annotation starts (M8).** Add a small cue-free human arm, and fix a hypothesis-blind adjudicator with annotator-wise analyses. Almost no extra annotator time is needed, and the human study becomes a validation of the construct *without* the miner's text, which is the paper's weakest link.

(Close runners-up: a human audit of 40 `BOTH_CHANGED_TO_NEW_BEHAVIOUR` rejections; a systematic qualitative analysis of the 33 counter-examples.)

## 6 Presentation

- **Length.** The body (abstract to declarations) is about 14,600 words, plus about 1,500 words of references and appendix. That is within the 12–15k target but at its upper edge, and the remaining work (HV results, M2, M5) will push it over. Suggested cuts, about 2,000 words:
  - RQ1 (§5, about 420 words, plus its framing in §1.2 and §9) is a disconnected injected-fault pilot whose own labelling was partly LLM-adjudicated. Reduce it to one motivating paragraph in §1, and move the detail to an appendix or the companion material.
  - Move §1.4 (new in this version) and §6.5 (specificity) to an appendix or the cover letter.
  - §8.1 to §8.2 can be compressed to one table plus one paragraph. The negative triage result needs Table 8 and the S5 McNemar test, not the full history of the hybrid and fallback designs.
  - §4.2 and §7.5 both describe mining and the funnel; merge them.
- **Structure.** The three-phase framing helps. The repeated "pre-registered / post hoc / descriptive" qualifiers, though necessary, make every paragraph heavy. A single **evidence-status table** early in §4 (each analysis, with status, data, verdict) would let the text drop most inline qualifiers. Table A2 and A3 nearly do this; merge them into one and move it to §4.
- **Figures.**
  - *Missing:* (1) a real forest plot (Figure 2 exists only as a specification); (2) a selection-funnel diagram in PRISMA style for Table 7; (3) a simple stacked bar or mosaic of kind × direction per sample, which conveys the asymmetry faster than Table 3; (4) a diagram of the blind re-description pipeline (writer → matcher → coder, with what each sees). Table 2 does not convey the information flow.
  - *Figure 1* as ASCII art must be redrawn. In its current form it duplicates the §4.1 bullet list; a compact version with only the phase boxes and the sample sizes would suffice.
- **Tables.**
  - *Table 4* has 11 columns. Split it into an OR block and an RD block, or move τ², Q and the MH OR to the appendix.
  - *Table 6* mixes agreement types in rows and columns and has many empty cells. Restructure it as one row per (data, comparison) pair with columns κ, n and agreement.
  - *Table 1's* Kinds D/A/U column duplicates Table 3's denominators. That is fine, but drop one of the two.
  - *Tables A1–A3* are useful for the archive but could go to supplementary material.
- **Prose.** Generally clear and appropriately hedged. Some sentences carry three or four numbers with intervals, for example §6.3 and §7.3. Moving secondary numbers into tables would help readability considerably.
