# Independent review: "Spec or Bug? Predicting Which Side Developers Repair When a REST API and Its Contract Disagree"

*Reviewed version:* `research/10_paper/R1_draft.md`, working draft v0.4 (447 lines). Line numbers below refer to that file.
*Supporting evidence consulted (read-only):* `08_experiments/E4–E13/*_PLAN.md`, `*_RESULTS.md`, `*_DEVIATIONS.md`, `E10_ADDENDUM.md`, the frozen score outputs, the mining keys and review-decision logs in `08_experiments/E7_mining/key/`, the coder task text and codes in `08_experiments/E2_labelling/e1x_blind/`, `X_specificity/SPECIFICITY_EXPLORE.md`, `R1_FINDINGS_SYNTHESIS.md`, `09_collab/reports/T52_report.md`, `10_paper/LICENSE_REVIEW.md`, `10_paper/REPLICATION_PACKAGE_PLAN.md`. I did not read `09_collab/human_check/**` or the E9 spot-check file.
*Reviewer perspective:* empirical SE, REST API testing, LLM-based measurement. The review assumes an extended journal version for TOSEM, TSE or EMSE.

---

## 1. Summary of claims and contributions

The paper asks which artifact developers change when a REST implementation and its OpenAPI contract disagree, and whether that can be predicted. The authors used a hypothesis-blind LLM miner to collect 248 divergence items from 174 contract-alignment fixes in 40 Java, Kotlin and Go OSS repositories. Each item is a one-line "contract says X; implementation does Y" proposition plus a parent-state excerpt package. Blind LLM coders (GPT family, and from E11 on also Claude) classify each divergence as DELIBERATE (Y produced by code written for it) or ACCIDENTAL (Y a side effect of an omission). The central finding is that kind strongly predicts repair direction: about 80% of deliberate divergences are repaired in the contract, against 0–16% of accidental ones. This holds in E7, in pooled E8/E8b with direction-blind propositions, in three later disjoint samples (E10, E12, E13; pooled 69/84 vs 6/50), at fix-cluster level, and with a second model family (cross-family κ 0.88–1.00). As a triage rule, kind does not beat a forced-choice LLM: pooled macro-F1 is 0.83 for the rule against 0.88 for the LLM, and the LLM is significantly better in E13. The secondary contributions are a pilot on fuzzing visibility (RQ1), synthetic and real-fix triage comparisons (RQ2), and a hash-frozen, pre-registered protocol with byte-identical re-scoring.

## 2. Overall assessment

**Recommendation for a top journal (TOSEM, TSE) as submitted: Reject and resubmit. For EMSE: Major revision, close to the reject/major boundary.**

The study is unusually careful about process. It has hash-frozen plans and scorers, disclosed amendments with their timing, a retracted post-hoc claim (l. 266), cluster-level sensitivity analyses, leave-one-repository-out checks, a new-repository replication chosen mechanically, and an honest negative result on triage (l. 356, l. 418). The independent numeric check (T52) found that the main contingency tables, Fisher p-values, CIs and κ values match their sources, and most of its ERROR-level wording issues have been fixed in v0.4. Few SE studies are this transparent about forking paths.

Process rigour is not the same as validity, though. The paper is not publishable in a top journal in its current form, for five reasons:

1. **There is no human ground truth for the core construct.** Every kind code, every proposition, every acceptance decision and every direction label was produced by an LLM. The only human check is a 20-item author spot-check that is still marked [TODO] (l. 388). The headline reliability figures (κ 0.85–1.00, l. 40) are agreement between instances of the same model, or between two models reading the same text. They are not inter-rater reliability in the usual methodological sense.
2. **The main replications inherit a known leakage channel.** The direction-aware miner's one-line proposition alone reproduces the kind code perfectly (44/44, κ = 1.0; l. 235). The direction-blind control (E8/E8b) was run only on the E7 and T47 items. All later "replications" (E10, E11, E12, E13) went back to the miner's propositions (E13_RESULTS "Threats", first bullet). The abstract's robustness chain (l. 12) therefore rests mostly on text that may encode the outcome.
3. **The sampling frame removes much of the phenomenon.** The decision logs record 184 candidates rejected as `BOTH_CHANGED_TO_NEW_BEHAVIOUR` and more than 1,300 deferred, against about 150 accepted candidates in the logged rounds. Only 1 of 248 accepted items is BOTH. Yet RQ1 reports that 27% of decidable defects needed both sides changed (l. 205). The binary SPEC/IMPL framing is partly produced by the acceptance filter.
4. **The practical claim is not evaluated.** The paper ends with a recommendation to tool builders (l. 16, l. 420), but its own data show that the kind rule is not a better triage method than a forced-choice LLM (l. 349, l. 356). It also never starts from what a tool actually produces: a runtime failure. Upstream code was never executed (l. 138).
5. **The statistics treat overlapping, clustered samples as independent evidence** (e.g. "third sample", l. 283; pooled p = 4.2 × 10⁻¹⁶, l. 12, l. 352). The inferential frame is a sequence of one-sided Fisher tests on 2 × 2 tables with zero cells. A single hierarchical model of all disjoint data would be more informative.

None of these problems is fatal to the research programme. Most can be fixed with the GPU workstation, Docker infrastructure (already used in the pilot; `PILOT_SUMMARY.md` §1) and a few human annotators the authors now have. A journal version that adds a properly powered human validation, observable-only propositions for all items, an open-weight replication with a contamination control, hierarchical re-analysis, and a dynamic end-to-end validation on a subset would be a strong EMSE paper and a credible TOSEM submission.

---

## 3. Major concerns

### M1. Construct validity: no human ground truth, and "reliability" is model self-consistency

**Why it matters.** The paper's dependent and independent variables are both LLM outputs:
- **Direction:** recorded by the LLM miner (l. 132).
- **Kind:** coded by LLM coders (l. 148–150).
- **Items themselves:** acceptance decided by the LLM miner (l. 122–124).

A journal reviewer will ask whether "deliberate/accidental" as operationalised here means what a developer or researcher would mean by it. They will also ask whether the miner's direction keys and acceptance decisions are correct.

**Evidence.**
- l. 40 presents "within-family reliability κ 0.85–1.00" as a property of the instrument. The sources show several perfect agreements between two sessions of the same model: C3/C4 67/67 (E8_RESULTS), C7/C8 41/41 (E9), C11/C12 and C13/C14 κ = 1.00 (E12, E13). E8_RESULTS itself warns that the errors "are probably correlated". Two samples from one model at high effort are close to a test–retest measure. They are not two raters.
- l. 312–315: cross-family κ 0.96, but "Both families read the same miner-written propositions". The paper correctly concedes that this agreement "cannot rule out a shared textual cue".
- l. 388: the only human validation is a pending 20-item spot-check "coded by the author". The author knows the hypothesis and is not blind in the usual sense. With n = 20, the 95% CI of κ is roughly ±0.3, so even a good result would be weak evidence.
- Direction labels are not validated either. In the pooled keys, 71 of 112 IMPL items (63%) have miner confidence 2, against 62 of 135 SPEC items (46%) (`E7_mining/key/*_key.csv`, field `confidence`). In the pooled E10 + E12 + E13 data, 39 of the 50 ACCIDENTAL items carry confidence 2. (This is my own cross-tabulation of the keys against the GPT final kinds; it reproduces the paper's 69/84 vs 6/50.) The cell that drives the result is the one where the truth label is least certain.
- The disagreement rule (C_a ≠ C_b → UNCLEAR, excluded; l. 412 and the plans) removes the hard cases from every table.

**What would satisfy me.**
1. **A human coding study** with at least 2, preferably 3, independent annotators who are blind to direction and hypothesis. They should code kind on a stratified random sample of at least 150 items, enough for a κ CI half-width of about ±0.10 at the observed prevalence. Report Krippendorff's α or Cohen's/Fleiss' κ with bootstrap CIs. Pre-register a target of α ≥ 0.70 for "acceptable" and ≥ 0.80 for "good", and report human–LLM agreement against the same targets.
2. **Re-running the kind × direction test with human codes** as the primary analysis of the journal version.
3. **A human audit of the miner** on a random sample of about 100 accepted items (direction key, "pre-existing mismatch" judgement, proposition accuracy) and about 100 rejected or deferred candidates (especially `BOTH_CHANGED_TO_NEW_BEHAVIOUR` and `NO_PARENT_MISMATCH`). Report precision and recall of the acceptance gate.
4. **Re-labelling the reliability figures in l. 40** as "intra-model consistency" and "inter-model agreement", and reporting them separately from human inter-rater reliability.
5. **A worst-case sensitivity analysis** that assigns every UNCLEAR item to the arm least favourable to the hypothesis.

### M2. Circularity and leakage: the outcome may be encoded in the predictor

**Why it matters.** This is the most serious threat to the main claim. Two circularity channels exist, and the paper only partly closes either.

**(a) Authoring leakage.** The miner saw the fix and wrote "implementation does Y". Once you know that the developer added a mapping, it is natural to write Y as "the mapper has no mappings"; once you know they edited the spec, it is natural to write Y as what the code explicitly does. The E13 ACCIDENTAL propositions show this pattern. They contain diagnostic, fix-informed mechanism language rather than observable behaviour:
- "output cleanup conversion **omits** PurgeOnDelete" (Q19, Q41);
- "the batch handler … **never reads** the supplied flagKeys" (Q18);
- "the DTO-to-model mapper **has no mappings** from those …" (Q06, Q51);
- "child records are selected or deleted **without constraining** …" (Q40, Q42).

The coder instrument then asks whether Y is "a side effect of an omission" (`TASK_CODE.md`). A proposition that already states an omission nearly answers that question. The A3 control confirms it: the proposition alone yields the kind code on 44/44 items (l. 235). The crude lexical check in E7_RESULTS (5/26 vs 4/18 cue words) is far too coarse to rule this out.

**(b) Conceptual near-tautology.** "DELIBERATE = code explicitly written to produce Y" is close to "the developer intended Y". And "the developer intended Y" is close to "the developer will keep Y and fix the contract". The more the coders infer intent rather than structure, the closer the predictor comes to a restatement of the outcome. The paper should discuss this openly. The interesting empirical claim is not that intended behaviour is kept. It is that intent is recoverable from the parent state alone, before the fix, by a reader who has not seen the fix.

**Evidence that the paper's controls are incomplete.**
- E8/E8b (l. 240–250) is the only direction-blind test, and it covers only the 86 E7 + T47 items. Within it:
  - the blind writer described a different divergence for 5 of 11 accidental E7 items (E8_RESULTS, cross-tab);
  - in E8b, W2 wrote NONE for 4 items, all accidental per P4 (E8_RESULTS, E8b miss-rate note);
  - P3's proposition-only κ fell to 0.488 in E8b, against 0.956 in E8.

  So direction-blind reading changes which divergences enter the sample, and the accidental arm survives at only 10 items.
- E10, E11, E12 and E13 all use the miner's propositions again (E11_RESULTS "What E11 does not show"; E13_RESULTS "Threats"). The abstract's "held in three further pre-registered samples" (l. 12) and the conclusion's robustness list (l. 412–417) are therefore all exposed to channel (a). Only "with direction-blind propositions" is not, and that is the smallest sample.
- Package files were chosen by the direction-aware miner, up to 8 implementation files (l. 142; E8_PLAN "Threats": the "files chosen around the miner's mismatch"). For IMPL fixes the selection plausibly centres on the faulty code, which may itself be a cue.

**What would satisfy me.**
1. **Observable-only propositions for all 223 confirmatory items.** These would be generated without access to the fix, by a direction-blind writer or by a template filled from a runtime observation (see M7). They should describe only externally visible behaviour, for example "returns `null` where the contract declares an array", and contain no mechanism words. Re-run the primary test with these.
2. **A mechanism-scrubbing ablation.** Rewrite the existing miner propositions to remove causal and mechanism clauses (omits/never/without/missing/has no …), have a human check that they stay faithful, and re-code them. If the association collapses, the paper's claim must change.
3. **A text-only leakage probe.** Train a simple classifier (bag-of-words logistic regression and a small fine-tuned encoder) to predict *direction* from the miner proposition alone, using leave-one-experiment-out or leave-one-repository-out cross-validation. If text alone predicts direction at macro-F1 ≈ 0.8, the kind coding adds little beyond the text.
4. **Package ablations:**
   - code only, with no proposition, so the coder must find the divergence itself, given only the operation;
   - contract only;
   - packages built by a fix-agnostic localiser (static route-to-handler resolution) instead of miner selection.
5. **Better framing.** Recast the contribution as "intent can be inferred from the parent state", discuss the tautology risk explicitly, and add a maintainer-intent validation (see §5, S8).

### M3. Memorisation and data contamination are untested

**Why it matters.** All items come from public, often popular repositories (harbor, keycloak, nifi, kratos, ditto …). The fixes date to 2024–2026, the same period as the training data of the GPT and Claude models used. A coder that has seen the post-fix version of a file can "recognise" which side changed. Stripping SHAs and messages (l. 141–143) does not prevent this, and the directory "boundary compliance" checks (l. 157) cannot detect it.

**Evidence.** The only check is a popularity split in E7 (E7_RESULTS: < 500 stars vs ≥ 500). Model versions are given as "gpt-6.1-sol" and "sonnet" with no snapshot or cutoff date (E8_RESULTS, E11_RESULTS). The manuscript does not discuss contamination at all in §6.

**What would satisfy me.**
1. Replicate with open-weight models whose training cutoff is documented. Restrict one analysis to fixes committed after the cutoff, and compare with pre-cutoff items.
2. Run an identifier-obfuscation ablation: consistently rename packages, classes, routes and project names. Report whether codes and triage labels change.
3. Run a memorisation probe: ask the model to complete the fix commit message or the post-fix hunk from the parent excerpt, and report the exact-match rate per repository.

### M4. Sampling and selection bias, including removal of the BOTH class

**Why it matters.** Every conditional probability in the paper is estimated under a heavily filtered sampling frame. A journal reviewer will want to know what population the results generalise to. The discussion already makes population-like claims, such as "developers repaired the contract in more than half of them" (l. 359).

**Evidence.**
- **Commit selection** requires correction cues such as `swagger`, `openapi` and `spec` in the message (l. 112). This favours commits whose authors thought of themselves as fixing the contract (SPEC). Implementation fixes are included only when the commit also touched, or mentioned, the contract surface.
- **The acceptance funnel is extreme.** In the logged review rounds (`review_decisions*.csv`), roughly 5,500 candidates were reviewed:
  - about 150 accepted (plus 105 `accepted_capped`);
  - more than 1,300 deferred;
  - more than 3,900 rejected, including 184 as `BOTH_CHANGED_TO_NEW_BEHAVIOUR` and about 990 as `NO_PARENT_MISMATCH`.

  Deferral and rejection were judged by the direction-aware miner. If they correlate with direction or kind (for example, accidental bugs fixed in larger, harder-to-establish commits: `TOO_LARGE_TO_ESTABLISH`), the 2 × 2 tables are biased. E13 reviewed only 947 of 12,832 candidates, 7.4% (l. 341, l. 396).
- **BOTH is essentially absent** (1/248), while the paper's own pilot says 27% of decidable defects need both sides changed (l. 205), and RQ1 argues that "single-sided blame is inadequate" (l. 204). §3.2 says BOTH is "excluded from the primary analyses" (l. 131). In practice it is excluded at acceptance (l. 124). The study therefore cannot say what kind predicts for the most complex class.
- **Repository-level selection:**
  - the E7 set dropped the three largest repositories for clone-speed reasons (E7_PLAN_AMENDMENTS A1);
  - E10 is dominated by one repository with 10 items from 2 fixes (l. 301);
  - in the pooled keys, 10 repositories contribute 10–13 items each.

**What would satisfy me.**
1. **A full funnel diagram** for every mining round (PRISMA-style): pool size, reviewed, each rejection and deferral reason, accepted, capped.
2. **A human audit** of a random sample of deferred and rejected candidates (M1.3), with the direction distribution of the rejected population estimated.
3. **A cue-free sampling arm.** Sample commits that touch both the contract surface and the handler of the same operation, without any message cue, and estimate how many are contract-alignment fixes and their direction. This gives at least a rough prevalence estimate.
4. **BOTH as a third outcome** (multinomial), or at least a separate descriptive analysis of the 184 BOTH rejections coded for kind.
5. **Removal of prevalence-style statements** (l. 359, l. 16 "stop assuming the implementation is wrong") unless (3) supports them.

### M5. Statistical analysis: non-independence, clustering, pooling, multiplicity and effect sizes

**Why it matters.** The paper's headline p-values look overwhelming (10⁻⁶ to 10⁻¹⁸), but most of the "replications" overlap, and items cluster within fixes and repositories.

**Evidence.**
- **Overlapping "samples".** E8/E8b re-describe the E7 and T47 items. E9 Part B re-labels the same 85 items. E11 re-codes E7 + T47 + E10. Yet:
  - l. 273 calls the E9 items "85 new items", contradicting l. 100 ("previously mined");
  - l. 283 calls E9 "the third sample with no accidental divergence repaired in the spec";
  - l. 360 speaks of "the first three confirmatory samples".

  There are only two independent item sets behind those three statements (E7's 44, T47's 41). The E11 result, p = 2.1 × 10⁻¹⁸ (l. 311), adds coder-family robustness but no new data.
- **Clustering.**
  - 248 items come from 174 fixes, and E10 has 40 items in 21 fixes.
  - The cluster tests collapse each cluster to its majority kind and majority truth and drop ties (E13_PLAN "Cluster rule"). That discards data and is not a model of within-cluster correlation. Repository-level clustering is handled only by leave-one-out p-values.
  - The pooled E10 + E12 + E13 Fisher test (l. 12, l. 352; p = 4.2 × 10⁻¹⁶) treats 137 items from 15+ repositories as exchangeable. It was pre-registered as *descriptive* (E13_PLAN "Pooled analysis"), but it appears as inferential evidence in the abstract.
- **Effect sizes.** The paper reports Haldane–Woolf ORs with zero cells, e.g. 81.3 [4.3, 1545] (l. 229) and 87.3 [4.7, 1626] (l. 250). These intervals are uninformative. Risk differences, or positive and negative predictive values with cluster-bootstrap CIs, would be interpretable.
- **One-sided tests throughout** (l. 188) are defensible for the first confirmatory test, but not for later replications whose direction is no longer in doubt. Two-sided CIs should be primary.
- **Multiplicity.** The study has more than 20 named hypotheses (H-E7-1/2, H-E8-1, H-E9-1, H-E10-1/2/3, H-E11-1/2, H-E12-1…4, H-E13-1…4) plus many sensitivity analyses. The kind association would survive any correction, but the triage comparisons would not. Examples are H-E10-2's reverse p = 0.0039, which rests on 2 of 21 clusters (l. 298), and H-E13-4's p = 0.016 (l. 349).
- **Inconsistent decision rules.** §3.5 states a minimum arm size of 8 (l. 191). E13 used 5 (E13_PLAN "INSUFFICIENT: fewer than 5"). E13's McNemar is two-sided; earlier comparisons are one-sided sign tests.
- **Triage metrics.** Macro-F1 counts abstentions as misses (l. 194). That conflates selective prediction with accuracy and favours forced choice by construction.

**What would satisfy me.**
1. **A single primary model on all disjoint confirmatory items** (E7 new, T47, E10, E12, E13; n ≈ 223): a mixed-effects logistic regression of SPEC on kind, with random intercepts for repository and fix (nested). Use Firth or a Bayesian GLMM with weakly informative priors to handle quasi-separation. Report the risk difference and predictive values with cluster-bootstrap (repository-level) CIs.
2. **A random-effects meta-analysis** of the per-sample log-ORs, or risk differences, on disjoint samples only. Give a forest plot replacing Figure 1, whose rows are not independent (l. 254).
3. **A strict separation in the text** between new data (independent evidence) and re-codings of old data (robustness of measurement). Remove "third sample" (l. 283) and "first three confirmatory samples" (l. 360).
4. **Holm correction**, or a declared single primary hypothesis per family, for the triage comparisons.
5. **Selective-prediction metrics** for triage: risk–coverage curves, accuracy at fixed coverage, and AURC. Report calibration where labellers give confidences.

### M6. Practical usefulness: is "repair direction" actionable, and does kind add anything over an LLM?

**Why it matters.** TOSEM and TSE reviewers will ask what a practitioner or tool builder gains. The paper concludes that kind is "an explanation, not a better triage method" (l. 16, l. 370). That is honest, but it leaves the actionable contribution thin.

**Evidence.**
- The forced-choice LLM beats or matches the kind rule:
  - E13: 0.93 vs 0.81, all 7 discordant items going to the LLM (l. 349, l. 356);
  - E12: identical predictions on 36/36 items (l. 334);
  - pooled: M1F 0.88 vs R 0.83 (l. 352).
- Neither pre-registered combination beats the LLM alone (l. 281, l. 298).
- Computing kind itself requires two LLM coders and a precise divergence description. A tool would also need an LLM to obtain it. So the claim that "Testing tools should … surface the divergence kind" (l. 16, l. 420) is untested in every respect: no tool computes kind from a failure, and no developer used it.
- **Asymmetry.** ACCIDENTAL → IMPL has high precision (0.88 pooled, l. 360), but many accidental cases (5xx, unhandled exceptions) are already treated as implementation bugs by fuzzers (l. 56, P015). The hard case is DELIBERATE, where the rule is right only about 4 times in 5 (l. 361). There the paper offers "a human decision", which is what tools do today.
- **Baselines.** There are no simple baselines beyond majority class (in E6/E7). Missing are a status-code or exception heuristic ("5xx or stack trace → IMPL, else SPEC"), a text classifier on the proposition, and a human expert.
- **Title.** "Predicting Which Side Developers Repair" over-promises relative to the conclusion. "Explaining …" or "What Predicts …" would match the evidence.

**What would satisfy me.**
1. **An end-to-end pipeline evaluation:** runtime failure (from Schemathesis, EvoMaster or RESTler at the parent commit) → automatic localisation → kind → routing. Score it against developer fixes (see S5).
2. **Baselines:** heuristic, text-only classifier, open-weight LLM, human expert.
3. **A small controlled study with developers** (see S9). Does showing the kind and its locator, alongside or instead of an LLM verdict, improve accuracy, calibration or time? This is where an "explanation" could show practical value even if it is not a better classifier.
4. **A cost model.** Misrouting a SPEC repair to code (breaking clients who relied on the deliberate behaviour) is not equivalent to misrouting an IMPL repair to the contract (legitimising a bug, l. 385). Report cost-weighted outcomes.

### M7. No dynamic validation: divergences are static claims never observed at runtime

**Why it matters.** The motivating problem is a *failing test* from a schema-based fuzzer (l. 8, l. 21). The study never executes upstream code (l. 138). So we do not know:
- (i) whether each divergence is observable at the API boundary;
- (ii) whether a fuzzer would ever report it;
- (iii) what such a report looks like as input to triage.

E8 found that blind static readers miss many accidental divergences, and suggested runtime tools as their "natural source" (E8_RESULTS, "Interpretation"). That conjecture is untested.

**Evidence.** RQ1 (l. 201–207) is a pilot on 4 SUTs with injected faults and is not connected to the 248 real items. The pilot already had Docker, Schemathesis 3.39, EvoMaster, mitmproxy and JaCoCo infrastructure (`PILOT_SUMMARY.md` §1), so the capability exists.

**What would satisfy me.** For a feasible subset of the 248 items (repositories with Dockerfiles or docker-compose; aim for 40–80 items across at least 10 repositories):
- build the parent and fix commits;
- run differential tests (fuzzer plus targeted requests derived from the proposition) to confirm that the divergence manifests at the parent and disappears at the fix;
- report the detection rate per kind and per fuzzer;
- feed the *fuzzer report* (not the proposition) to the blind kind and triage pipeline.

This would turn RQ1 into a real bridge to RQ3 and give the leakage-free input that M2 asks for.

### M8. External validity: languages, frameworks, contract style and corpus

**Why it matters.** Repair direction plausibly depends on development style. In code-first projects (springdoc or JAX-RS annotations, swag in Go), the contract is generated from code, so a deliberate code choice "wins" almost by construction. In design-first projects with a checked-in YAML, the spec may have independent authority.

**Evidence.**
- Java, Kotlin and Go only (l. 10, l. 391), OSS only, 40 repositories, and REST/OpenAPI only.
- The keys record `contract_kind`: about 74 items have annotation surfaces and 174 have spec files. The paper never stratifies by it.
- My own cross-tabulation of the pooled E10 + E12 + E13 GPT kinds:
  - annotation surfaces: DELIBERATE → SPEC 8/10, ACCIDENTAL → SPEC 0/16;
  - spec files: 61/74 vs 6/34.

  The association appears in both strata, but the accidental share differs markedly (16/26 vs 34/108 decided items). Base rates and rule precision likely differ by contract style.
- No Python (FastAPI, DRF + drf-spectacular), TypeScript (NestJS), C# (Swashbuckle) or Ruby (rswag) projects. These ecosystems dominate public OpenAPI usage.
- No industrial or closed-source services. Yet the RESTest evidence the paper cites as motivation is industrial (l. 58).

**What would satisfy me.** A larger, stratified corpus (see S6) with contract style (code-first vs design-first), language and framework as pre-registered moderators in the hierarchical model of M5. Also discuss transfer to GraphQL/gRPC schemas, or explicitly scope it out.

### M9. Novelty and positioning against related work

**Why it matters.** "Which artifact is wrong when two artifacts disagree?" has been studied outside REST, and journal reviewers will know that literature. Without it, the novelty claim (§2.4, l. 77–81) looks narrower than it is, and the deliberate/accidental finding may read as intuitive.

**Evidence.** §2 covers REST testing and spec inference well, but omits several directly analogous lines of work:
- **Test vs code.** Is a failing test caused by a product bug or by an obsolete test? See Hao et al., "Is This a Bug or an Obsolete Test?", ECOOP 2013, and the test-repair literature.
- **Documentation vs code.**
  - Comment–code inconsistency detection and update: Tan et al.'s @tComment (ICST 2012), which also reports whether the comment or the code was at fault; Wen et al.'s large-scale study of code–comment inconsistencies (ICPC 2019); just-in-time inconsistency detection (Panthaplackel et al., AAAI 2021).
  - API documentation directive defects (Zhou et al., DRONE, ICSE 2017).
- **OpenAPI/REST API evolution and breaking-change studies.** These bear on why developers prefer spec edits (client compatibility).
- **LLMs as annotators in SE.** E.g. Ahmed et al., "Can LLMs Replace Manual Annotation of Software Engineering Artifacts?" (MSR 2025), and the emerging guidelines for empirical studies involving LLMs. These directly bear on M1.

Some citations are only placeholders (l. 26, "the TOSEM study of specification/SUT discrepancies" has no reference), and several are marked as verified from abstracts only (l. 52). Two companion studies by the same authors are mentioned (l. 83–87). A journal will require an explicit statement of overlap in data and items.

**What would satisfy me.**
1. A related-work section that positions the deliberate/accidental construct against intent-inference and inconsistency-resolution work in other artifact pairs.
2. A clear statement of what is new: the REST setting, prediction from the parent state, evaluation on real fixes, and pre-registered LLM measurement.
3. All references verified from full text.
4. An overlap statement for the companion studies.

### M10. Reproducibility of LLM-based measurement

**Why it matters.** The paper's contribution 5 is a reproducible protocol (l. 47–49). Re-scoring frozen outputs (l. 437) is valuable, but it reproduces arithmetic, not measurement. A third party cannot regenerate the codes.

**Evidence.**
- **Unpinned, closed models.** Coders and labellers were closed models accessed through agentic CLIs ("gpt-6.1-sol", "sonnet"), with no snapshot identifier, temperature or seed reported. These products change silently.
- **Single runs.** Each role ran once (E13_PLAN "Stop rules"), and run-to-run variance is unknown. Several runs were interrupted by usage limits and resumed (E9, E10 RESULTS), which changes context.
- **Agentic shell access.** Coders had shell access and ran helper scripts. In some runs they compared files across items despite the instruction not to (E11 and E12 deviations). This makes the "instrument" partly a function of tool use.
- **Withheld transcripts.** Transcripts that echo upstream patches are withheld (l. 437; REPLICATION_PACKAGE_PLAN tier D), so the blinding audits cannot be checked independently.
- **Archive not deposited.** The anonymised archive exists locally but is "not deposited yet" (REPLICATION_PACKAGE_PLAN, Status), while l. 430 says it "accompanies this submission".
- **Scope of the reproduction script.** The pilot, E4/E5 and the specificity analysis are outside `reproduce_scores.sh` (l. 437).
- **LLM supervision of the design.** Several design decisions were "supervisor-delegated" to an LLM agent that had already opened the keys (E8_PLAN "Claude's status"; E10–E13 results headers). Examples are the E8b extension (B1), the E10 addendum and the T50b continuation. The disclosure section (l. 439–447) should say plainly which methodological decisions were taken by an LLM agent, and which by a human, and when.

**What would satisfy me.**
1. A full replication of the coding and triage roles with at least two open-weight models, using pinned weights, fixed decoding, and 3–5 repeated runs per role. Report the variance of codes and of the key statistics.
2. Non-agentic prompting (fixed context, no shell) as a robustness condition.
3. Deposit of the archive with a DOI before submission.
4. Redacted transcripts, or at least published hashes plus an independent auditor's attestation.
5. A decision log stating who (human or LLM) made each protocol decision.

### M11. Scope and reporting of RQ1/RQ2: under-specified for a journal

**Why it matters.** RQ1 and RQ2 currently read as a compressed record of earlier experiments rather than studies a reader could evaluate or replicate.

**Evidence.**
- **RQ1** (l. 201–207) gives five bullets from a pilot on four SUTs, with no description of the SUTs, the fault operators (`specmut` classes), the fuzzing budget, the noise-floor definition, or how the 161 baseline defects were labelled (by LLM labellers plus adjudication, per the pilot sources).
- **RQ2** compares an "M2 codebook + intent tool" (l. 212) that is never described in the paper. E4's injected faults are author-generated, and the E6 real-fix comparison has n = 18 (l. 216).
- Table 4.2 gives two numbers per cell without explaining that they are two labellers.
- The E-numbered narrative (E1–E13, T42–T50, C1–C14, K1–K6, W, J, P, L, F, Y, G …) is very hard to follow. Readers must reconstruct which items overlap.

**What would satisfy me.**
1. Restructure around a small number of studies: Study 1 (visibility, if kept), Study 2 (construct and leakage controls), Study 3 (replication on new repositories), Study 4 (triage).
2. Put the full experiment lineage in an appendix with an item-overlap matrix.
3. Either develop RQ1 into a proper study tied to the real items (M7) or drop it.
4. Fully describe M2, the injected-fault generator, and every prompt, in an appendix.

---

## 4. Minor concerns

1. **l. 1, title.** "Predicting" conflicts with the conclusion that kind is an explanation, not a better predictor (l. 370). Consider "What Predicts Which Side Developers Repair …" or "Explaining …".
2. **l. 3.** The working-draft note and the [TODO]/[E9] markers must go. §4.4 still carries "[E9]" in its heading (l. 268).
3. **l. 12.** "p < 10⁻⁴" for E7 should be the exact value (4.1 × 10⁻⁶ per T52), for consistency with the other exact p-values. "p = 4.2 × 10⁻¹⁶" conveys spurious precision for a clustered, descriptive pooled test; drop it from the abstract.
4. **l. 12, l. 341.** "15 repositories never used before": 20 were selected and 15 contributed items. State both in the abstract or say "drawn from 20 new repositories".
5. **l. 16, l. 420.** The normative recommendation to tool builders is not supported by an evaluation; soften it or support it (M6).
6. **l. 26.** Missing citation keys for RESTifAI, the "TOSEM study" and the RESTest bug reports.
7. **l. 39 vs l. 97.** The corpus counts "E6 25" items, but E6 is "18 real fixes, 11 repos" in Table 3.1 and n = 18 in §4.2. Explain the 25 vs 18 difference (the exploratory E7 set).
8. **l. 40.** "κ 0.85–1.00" mixes within-family coder pairs from several samples. Give a per-sample table.
9. **l. 100 vs l. 273.** E9 items are "previously mined" in Table 3.1 but "85 new items" in §4.4. Fix l. 273.
10. **l. 112.** List the full cue lexicon and report how many candidates each cue retrieved. Words like `fix` and `correct` are extremely broad.
11. **l. 142.** "At most 8 implementation files": report the distribution of package size by direction. If IMPL packages are systematically smaller or larger, that is a cue.
12. **l. 150, l. 307.** Report the exact Claude model snapshot used as "sonnet", and the GPT snapshot.
13. **l. 160, l. 159.** Say explicitly that one scorer was modified after freezing (E12 D1), even if mechanically. The sentence "Every freeze was re-verified before scoring" should note the two documented exceptions (cf. `check_freezes.py`).
14. **l. 191 vs E13_PLAN.** The minimum arm size is 8 in §3.5 but 5 in E13. Report the per-experiment thresholds in a table.
15. **l. 203.** "34 of 61 fresh runs" and "6 of 25" need the noise-floor definition and the run unit.
16. **l. 207.** "EvoMaster (20/26) and Schemathesis (19/26)": 26 of what? Define the denominator.
17. **l. 212–216, Table 4.2.** The paired numbers ("0.86, 0.88") need column definitions (labeller 1/2) and n for E4.
18. **l. 229, l. 250.** Replace or supplement Haldane–Woolf ORs with risk differences. The CI [4.3, 1545] carries little information.
19. **l. 252–261, Figure 1.** Plotting non-independent rows invites double counting. Use a forest plot of disjoint samples and show re-codings in a separate panel.
20. **l. 261.** Report the accidental → SPEC cases qualitatively. Six items from a few fixes are the most informative counter-examples for the theory, and they deserve a short case analysis, as do the 15 DELIBERATE → IMPL cases ("intent changed", l. 356 / E13_RESULTS).
21. **l. 266.** Good practice to retract. Also note that the pre-registered E8b miss-rate test excluded NONE, and that with NONE counted the descriptive picture differs (9/15 vs 8/26; E8_RESULTS).
22. **l. 285.** The post-hoc 0.976 fallback result did not replicate (E10). Say so here, not only in §4.5.
23. **l. 360.** "precision 0.88 [0.76, 0.94]": state that this is item-level and give the cluster-bootstrap interval.
24. **l. 375–380.** The specificity analysis is post hoc on samples already scored (SPECIFICITY_EXPLORE.md header). Label it exploratory in the section heading, not only in the bullet.
25. **l. 385.** "Some SPEC repairs may legitimise a bug": quantify it, for example with a human review of SPEC repairs that changed documented error semantics.
26. **l. 388.** Remove the [TODO] and replace it with the human study of M1. A 20-item author check should not be the human validation of a journal paper.
27. **l. 406.** "Some mining stages previewed candidates beyond their final prefix": quantify per stage and state whether previews exposed direction.
28. **l. 428.** Redistributing CC BY-NC 4.0 excerpts (W15, V14) may conflict with some journals' open-artifact policies and with artifact badges. Consider excluding them and reporting the sensitivity analysis, as already done for W01/W16/W32.
29. **l. 437.** Say which output files the 15 byte-identical outputs are, and give the archive DOI.
30. **l. 439–447.** The AI-use disclosure should name the model versions and state that LLM agents also made design decisions (M10), not only "drafting and editing".
31. **Style.** The manuscript is mostly bullet lists. Journal reviewers expect argued prose, a running example (one item traced from proposition to kind to fix), and a consolidated threats section following a standard taxonomy (construct, internal, external, conclusion validity).
32. **Terminology.** "Confirmatory (INSUFFICIENT)" (l. 100) and "confirmatory (pooled)" (l. 99) are confusing labels in an overview table. Separate "pre-registered" from "verdict".

---

## 5. New studies and extensions for a strong journal paper (ranked by value for effort)

The ranking weighs how much each study changes a top-journal reviewer's verdict against the effort, given a GPU workstation, existing Docker and fuzzing infrastructure, and a few recruitable annotators.

### S1. Hierarchical re-analysis of existing data (very high value, very low effort, 1–3 days)
- Mixed-effects logistic model (random intercepts for repository and fix) on the ≈ 223 disjoint confirmatory items, with Firth or Bayesian handling of separation. Include `contract_kind` (code-first vs design-first), language, and miner confidence as covariates.
- Random-effects meta-analysis across E7, T47, E10, E12 and E13, with risk differences and a forest plot.
- Worst-case UNCLEAR sensitivity, Holm-corrected triage comparisons, and risk–coverage curves.
- This addresses M5 and part of M8 with no new data.

### S2. Leakage ablations on existing items (very high value, low effort, about 1 week)
- **(a)** Observable-only re-description of all 223 items by a direction-blind writer, prompted to state only externally visible behaviour, with a banned-mechanism lexicon. Run a human faithfulness check on a sample of 50.
- **(b)** Mechanism-scrubbed versions of the miner propositions.
- **(c)** A text-only direction classifier as a leakage probe (cross-validated by repository).
- **(d)** Package ablations: code only with operation, contract only, and fix-agnostic file selection.
- Pre-register the expected outcomes. This is the single most important robustness test for the main claim (M2).

### S3. Human validation study (very high value, moderate effort, 2–4 weeks)
- **Annotators:** 3 annotators with at least 2 years of backend/REST experience, blind to direction and hypothesis. None of the authors codes primary data; an author can adjudicate.
- **Sample:** at least 150 items, stratified by experiment, repository and LLM-coded kind, oversampling ACCIDENTAL and LLM-UNCLEAR items. Use a 20-item calibration round that is excluded from the analysis.
- **Inputs:** the observable-only propositions from S2a plus the packages. A second condition with the miner propositions estimates the wording effect in humans.
- **Targets:** pre-register Krippendorff's α ≥ 0.70 (acceptable) and ≥ 0.80 (good) for human–human agreement, and human–LLM κ ≥ 0.70. Report bootstrap CIs. At n = 150 and κ ≈ 0.8 the half-width is about 0.08.
- **Analysis:** kind × direction with human codes as the primary journal result. Also have the humans predict *direction* directly, which gives a human triage baseline for M6.
- **Miner audit (same annotators):** 100 accepted items (direction key, pre-existing mismatch, proposition accuracy) and 100 rejected or deferred candidates (M1.3, M4.2).

### S4. Open-weight replication with a contamination control (high value, low–moderate effort, 1–2 weeks of GPU time)
- **Models:** at least two or three open-weight families with documented cutoffs, run locally with pinned weights and deterministic decoding, plus 3–5 sampled runs to estimate variance. Candidates: a ~30B code model and a ~70B general model, quantised if needed, and a small model (~7–8B) to test how the instrument scales.
- **Mode:** non-agentic, single-context prompting, with the identical frozen TASK text adapted only for format.
- **Contamination:**
  - split items by fix date relative to each model's cutoff;
  - identifier-obfuscation ablation;
  - memorisation probe (complete the post-fix hunk).
- **Deliverable:** a fully re-runnable measurement pipeline, which directly strengthens contribution 5 (M3, M10).

### S5. Dynamic, executable validation and an end-to-end pipeline (high value, high effort, 4–8 weeks)
- **Subset:** 40–80 items from repositories that build in Docker, ideally balanced by kind and direction.
- **Validation:**
  - build the parent and fix commits;
  - confirm that each divergence manifests at runtime, by targeted requests plus Schemathesis and EvoMaster, and disappears after the fix;
  - report the detection rate by kind and by fuzzer, which turns RQ1 into a study of the real items.
- **End-to-end:** fuzzer report → automatic localisation (route-to-handler, stack trace) → kind coding → routing. Compare with M1F and the human baseline on the same inputs.
- **Bonus:** run the tools on the *current* HEAD of the 40 repositories, and triage the open divergences they find (this feeds S7).

### S6. Larger, multi-language, stratified corpus (high value, high effort, 4–8 weeks of mining plus coding)
- **Scope:** add Python (FastAPI, DRF/drf-spectacular, connexion), TypeScript (NestJS, express-openapi-validator) and C# (ASP.NET + Swashbuckle). Target at least 150 repositories and at least 800 items, with at most 2 items per fix and at most 10 per repository.
- **Sampling:** stratify by design-first vs code-first. Use one cue-free sampling arm (M4.3) to estimate prevalence. Keep the BOTH class as a third outcome.
- **Mining:** with an open-weight miner, the human-audited precision from S3 applies directly. Freeze pools before review, as now.

### S7. Prospective study (very high credibility, moderate effort, long calendar time of 3–6 months)
- **Setup:** monitor, for example, 100–200 active repositories for newly opened issues or PRs that report a contract/implementation mismatch, or for fuzzer findings from S5.
- **Predictions:** for each, record kind and a direction prediction (rule, open-weight LLM, human), time-stamped and hashed in a public registry (OSF), *before* resolution. Score them after maintainers resolve it.
- **Why:** this eliminates contamination, hindsight-written propositions and selection on resolved fixes. It is the strongest possible evidence for "predicting".

### S8. Maintainer survey or interviews on intent (medium-high value, moderate effort, response-rate risk)
- **Ask:** contact the authors of the 174 fixes (ethics approval required; GDPR considerations for EU projects). For their fix, was the pre-fix behaviour intended? Why did they change the spec or the code? What was the role of client compatibility, generated specs, or review norms?
- **Expectation:** even a 15–25% response rate (25–40 fixes) gives independent validation of the "deliberate = intended" construct. It also gives qualitative explanations for the counter-examples (accidental → SPEC, deliberate → IMPL).

### S9. Developer triage study (medium-high value, high effort, 4–6 weeks)
- **Design:** within-subject, 12–24 developers, 8–12 divergences each, drawn from S5 where possible. Conditions:
  - (i) failure only;
  - (ii) failure + LLM verdict;
  - (iii) failure + kind + locator;
  - (iv) both.
- **Measures:** accuracy against the developer fix, confidence calibration, time, and perceived usefulness (NASA-TLX or SUS-style).
- **Why:** this is the test of the "explanation, not a classifier" positioning (M6). If kind helps humans decide deliberate cases even where it does not beat an LLM, the paper gains a clear practical contribution.

### S10. Baselines and cheap ablations (medium value, low effort, days)
- **Heuristic baselines:** "5xx/exception/null → IMPL, else SPEC"; status-code family; contract-specificity only.
- **Model baselines:** a small fine-tuned classifier on proposition + code with repository-level CV, and few-shot vs zero-shot LLM triage.
- **Prompt sensitivity:** paraphrased instrument definitions, and with/without examples.

### Suggested minimum package for a TOSEM/TSE submission
S1 + S2 + S3 + S4 + S5 (subset) + S10. Add S9 or S7 for a decisive practical contribution.

### Suggested minimum package for EMSE
S1 + S2 + S3 + S4 + S10, with S5 strongly recommended.

---

## 6. Suggested target journals (ranked)

1. **Empirical Software Engineering (Springer EMSE).**
   - *Rationale:* the best fit for a pre-registered, explanation-oriented empirical study with negative triage results. EMSE values transparency, replication and open science, and is the journal-first venue associated with MSR's Registered Reports track (check the current call).
   - *Reviewers will demand:* human validation of LLM-coded constructs (S3); a proper treatment of clustering (S1); an explicit leakage analysis (S2); a deposited replication package; a standard threats-to-validity structure; and positioning against the LLM-as-annotator literature.
2. **ACM Transactions on Software Engineering and Methodology (TOSEM).**
   - *Rationale:* the most prestigious fit if the paper becomes "an empirically grounded theory plus an evaluated triage approach". The REST testing community publishes there (the cited TOSEM discrepancy study).
   - *Reviewers will demand:* a clear actionable contribution (end-to-end pipeline from tool failures, S5; developer study, S9); novelty against the test-vs-code and comment-vs-code literature; open-weight reproducibility (S4); a multi-language corpus (S6); and a strong artifact.
3. **IEEE Transactions on Software Engineering (TSE).**
   - *Rationale:* similar bar to TOSEM, with a somewhat stronger preference for technique or tool contributions with quantitative evaluation.
   - *Reviewers will demand:* everything listed for TOSEM, with more weight on the triage technique beating strong baselines. As it stands the kind rule does not beat M1F, so TSE fits only if the journal version contributes an improved method, such as kind-aware LLM triage evaluated prospectively.
4. **Information and Software Technology (IST) or Journal of Systems and Software (JSS).**
   - *Rationale:* fallback venues that would accept a well-reported version of the current study with human validation (S3) and re-analysis (S1), without the large extensions.
   - *Reviewers will demand:* human validation, clearer exposition, stronger related work, and an available artifact.

*Alternative route:* a Registered Report for the journal extension (S2–S5 pre-registered as Stage 1) through an MSR/ESEM registered-reports track leading to EMSE. The authors' pre-registration discipline makes this route natural, and in-principle acceptance protects the confirmatory design.

---

### Reviewer's confidence
High for the methodological concerns (M1, M2, M4, M5, M10), which are checked against the source files. Medium for the exact related-work pointers in M9, which come from my own knowledge and should be verified by the authors. The quick cross-tabulations reported in M1 and M8 (miner confidence by direction and kind; `contract_kind` strata) are my own re-computations from the frozen keys and GPT codes; they reproduce the paper's pooled 69/84 vs 6/50 exactly.
