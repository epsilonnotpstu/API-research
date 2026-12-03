# Review 1 (Claude, simulated journal reviewer; target ACM TOSEM / Springer EMSE) — R1 draft v0.4

## Summary
The manuscript asks which artifact developers repair when a REST implementation and its OpenAPI contract disagree. It mines 248 divergence items from 174 contract-alignment fixes in 40 Java, Kotlin and Go services. Blind LLM coders label each divergence DELIBERATE or ACCIDENTAL. Across several hash-frozen, pre-registered samples, the paper shows a strong association between this kind and the repair side:
- E7: 26/33 vs 0/11;
- pooled E10–E13: 69/84 vs 6/50.

The association also holds at fix-cluster level and with coders from two model families. A secondary line compares LLM, codebook and kind-rule triage, and finds LLM triage accurate on average but unstable across samples.

The protocol discipline is unusually high for LLM-coded empirical SE: freezes, deviation logs and byte-identical re-scoring. That is a genuine strength.

## Overall assessment (for a top journal)
**Major revision.** The core finding is plausible, interesting and robustly replicated *within the measurement instrument*. As submitted, however, the evidence rests entirely on LLM judgements, against an outcome that the instrument may partly encode. A journal reviewer will not accept the central claim without human-validated labels and a demonstration that "kind" adds information beyond trivial, mechanically observable cues. The paper is also organised as a chronological lab notebook (E1–E13, T42–T50) rather than a study design. Both problems are fixable.

## Major concerns

**M1. No human ground truth for the explanatory variable (construct validity).**
- Every kind label is produced by LLMs: GPT and Claude coders, l.149–150, §4.6.
- The only human check is a 20-item spot-check that the author codes alone, which is still a [TODO] at l.388.
- Cross-family κ (0.88–1.00) shows that two LLM families read the same text the same way (l.315). It does not show that they are right.
- *Fix:* two trained human annotators, independently, on a stratified random sample of at least 100–120 items (both kinds, both directions, all samples), with a written guideline, a calibration round on separate items, and blinding to direction. Report:
  - human–human κ (target ≥ 0.7);
  - human vs LLM κ;
  - **the kind → direction association recomputed with human labels**.

**M2. Risk that "kind" partly encodes the outcome (circularity / obviousness).**
- DELIBERATE is defined as "behaviour produced by code explicitly written for it" (l.163–170).
- If the code was written on purpose, keeping it and updating the contract is close to definitional.
- The proposition-only control reproduces the kind from one line of text (44/44, l.235). That shows the kind is in the wording.
- E8b controls for the miner's knowledge of direction, but not for the possibility that the construct is a re-description of "intended behaviour".
- *Fix:*
  1. An **operational, mechanically extractable** version of kind, built from objective features of the parent state: a 5xx/exception path, an explicit throw or guard, an annotation-declared constraint, a framework default, a null-dereference pattern. Show that it reproduces the association.
  2. **Simple baselines** that any reviewer will try first, with kind's added value measured over them:
     - "5xx/exception → IMPL";
     - "explicit status or validation code present → SPEC";
     - "contract field optional/generic → SPEC".
     Report AUC or macro-F1 differences under repository-grouped cross-validation.
  3. Discuss explicitly why the association is not trivially true. For example, one in five deliberate divergences is still fixed in the code (l.361), and the paper should explain why.

**M3. Statistical modelling ignores the data structure in the primary analysis.**
- **Current analysis.** Item-level Fisher tests on 2 × 2 tables, with cluster-level tables run as sensitivity checks (§3.5).
- **Why this is not enough:**
  - Items are nested in fixes, fixes in repositories, and repositories in samples.
  - Several "replications" share items or repositories (l.254–260).
  - The ORs have enormous intervals (81.3 [4.3, 1545], l.229).
- **Fix:**
  - The primary model should be a **mixed-effects logistic regression**: direction ~ kind + (1 | repository) + (1 | fix), with sample as a fixed or random effect.
  - Add a **random-effects meta-analysis** of per-sample ORs, with I² heterogeneity.
  - Report effect sizes with CIs (risk difference, OR), not only p-values.
  - Correct for, or justify, the many tests (E7–E13, H-E7-2 and others).

**M4. Selection and sampling bias; unknown prevalence.**
- **Selection pipeline:**
  - Items come from commits with correction cues (l.112), reviewed by an LLM miner.
  - The miner accepts only fixes that resolve a pre-existing mismatch (l.122).
  - Items that changed BOTH sides (27% of baseline defects in the pilot, l.204) are excluded from the primary analyses.
- **Corpus:** three JVM/Go ecosystems in open source.
- **Consequences:**
  - The study cannot estimate how often each direction occurs in practice. E13 reviewed only 7% of its pool (l.396).
  - Excluding BOTH may inflate the separation between kinds.
- **Fix:**
  - Analyse BOTH as a third outcome, or as a sensitivity analysis.
  - Report the miner's rejection reasons.
  - Add a **new ecosystem sample**: TypeScript (NestJS/Express) and Python (FastAPI/Django REST), where contract-first and code-first practices differ.
  - Estimate prevalence on a random (not cue-ranked) sample of contract-touching commits.

**M5. The practical claim is not evaluated where it would be used.**
- **The claim:** tools should "surface the divergence kind" (l.16, 420).
- **The evaluation:** all of it uses historical fixes and LLM reading of code, not failures produced by a testing tool. RQ1 (the pilot) is thin and descriptive (§4.1).
- **Fix: an end-to-end study.**
  1. Rebuild the parent versions of a subset of services (Docker).
  2. Run Schemathesis or EvoMaster, and check whether the historical divergence is detected.
  3. Classify the failure's kind from **runtime evidence** (status class, stack trace, schema diff) plus code, and predict the repair side.

  Even 30–50 replayed fixes would turn the implication into evidence.

**M6. The triage contribution is weak and sample-dependent.**
- **Current state.**
  - Macro-F1 ranges from 0.57 to 0.93.
  - The pre-registered hybrid tests were INSUFFICIENT or NOT_BETTER (§4.4–4.5).
  - The kind rule loses to a forced-choice LLM on E13.
- **Fix: either one of these.**
  - Demote triage to a secondary finding, with honest framing.
  - Or build one well-specified triage method, for example kind (human-validated or mechanical) + LLM + evidence. Evaluate it with repository-grouped cross-validation on all 248 items, plus a held-out fresh sample, and report calibration (abstention vs error).

**M7. Reproducibility of LLM instruments.**
- All coders are proprietary models whose versions change.
- *Fix:* replicate kind coding and triage with **open-weight models** (for example Qwen2.5-72B, Llama-3.3-70B, DeepSeek), run locally with fixed seeds and logged decoding parameters. Report agreement with the proprietary codes. This also gives a third model family.

## Minor concerns
- **m1.** Restructure the study as a **3-phase design** with one overview figure, and move experiment IDs, task IDs and file names to an appendix and the replication package. The phases are:
  1. exploratory (pilot, E4–E6);
  2. confirmatory (E7–E8b, E10–E12);
  3. generalisation (E13, plus new extensions).
- **m2.** Related work needs depth for a journal:
  - code–documentation and code–comment inconsistency detection;
  - API documentation errors;
  - specification mining and inference (Respector and others);
  - issue misclassification, "it's not a bug, it's a feature" (Herzig et al., ICSE 2013);
  - API evolution and breaking changes, including the companion work;
  - LLM-as-annotator validity in SE.
- **m3.** Define every acronym and label at first use (M1, M1F, R, HYB, SAME, …), or rename them descriptively.
- **m4.** Report the distribution of items per repository and per fix, and the miner's acceptance and rejection statistics, in a table.
- **m5.** Specificity (H-E7-2) is unstable and overlaps with kind. Either drop it or model it jointly (kind + specificity + interaction) in the mixed model.
- **m6.** The abstract mixes too many numbers. A journal abstract should state the design, n, the headline effect with CI, the human-validation result, and the implication.
- **m7.** "Upstream code was never executed" (l.138) becomes a limitation once the paper claims runtime implications. The end-to-end study (M5) addresses it.

## What would make it a strong journal paper (ranked by value for effort)
1. **Human validation study (M1).** 2 annotators, about 120 items, κ, and the association with human labels. *Effort: ~2 weeks of annotator time. No compute.*
2. **Mixed-effects model, meta-analysis, cluster bootstrap and simple mechanical baselines (M2, M3).** *Days. CPU.*
3. **Open-weight LLM replication (M7).** *Days. GPU workstation (≥ 48 GB VRAM for 70B at 4-bit, or 24 GB for 32B).*
4. **New-ecosystem sample (M4): TypeScript and Python, about 100 items,** same frozen protocol. *1–2 weeks. Mining is CPU; coding uses the open models on GPU.*
5. **End-to-end replay study (M5): 30–50 fixes, Docker + fuzzer.** *2–4 weeks. Workstation.*
6. **Developer validation (survey or interviews of maintainers of sampled fixes).** It asks whether the kind matches their reason for choosing the repair side. *Needs ethics approval. Optional.*
7. **A rewrite into journal structure** (m1–m6), about 12–15k words.
