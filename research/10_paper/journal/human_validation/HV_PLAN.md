# HV plan: human validation of divergence-kind labels (journal extension of R1)

Pre-registered by Claude (supervisor-delegated) on 2026-12-03, before any human label exists. This plan, `score_hv.py`, `test_score_hv.py`, `ANNOTATOR_GUIDE.md` and `build_kit.py` are hash-frozen in `hv_plan_freeze.sha256` before the kit is handed to annotators. Scoring runs once, after both annotation sheets and the adjudication sheet are complete and frozen (`hv_outputs_freeze.sha256`).

## Why
- Every divergence-kind label in R1 comes from LLM coders.
- A journal (target: Springer *Empirical Software Engineering*) will require human labels on a substantial sample, and a test of whether the kind → repair-direction association holds with human labels.

## Population and sample
**Population.** The 222 items of the five confirmatory new-item samples with direction SPEC or IMPL:

| Sample | Items |
|---|---|
| E7 new | 44 |
| T47 | 41 |
| E10 | 40 |
| E12 | 36 |
| E13 | 61 |

The single BOTH item is excluded.

**Main sample.** n = 120, stratified by sample with proportional allocation (largest remainder). Within each sample: `random.Random("hv-20261203:" + sample).sample(sorted ids, k)`.

**Calibration set.** 10 items drawn from the other 102, with `random.Random("hv-calib-20261203")`. These are used only for annotator training and discussion, and are never scored.

**Presentation.**
- Items are renamed `H001`–`H120` (`C01`–`C10` for calibration) in an HMAC-shuffled order, using a salt kept in `key/`.
- Annotators see only the proposition, the contract excerpt and the implementation files: the same material the LLM coders saw.
- They do **not** see the repair direction, the LLM codes, the repository history or the hypotheses.

## Annotation
- **Annotators.** Two trained annotators, A and B. They must be software engineers or graduate students familiar with REST and OpenAPI, and must not be authors of the mined projects.
- **Procedure.** Each annotator works independently on the 120 items, using `ANNOTATOR_GUIDE.md`. They record `divergence_kind` (DELIBERATE / ACCIDENTAL / UNCLEAR), `contract_specificity` (SPECIFIC / GENERIC / UNCLEAR), `confidence` (1–3) and a short note.
- **Adjudication.** Items where A and B disagree on `divergence_kind` go to a third person or to a joint discussion, recorded in `adjudication.csv`. The adjudication never sees directions.
- **Consensus kind.** Agreement of A and B, else the adjudicated value.

## Hypotheses and measures (α = 0.05)
- **H-HV-1 (human reliability).**
  - Claim: Cohen's κ between A and B on `divergence_kind` (3 categories) is at least 0.60.
  - Report: κ with a repository-cluster bootstrap 95% CI (2,000 resamples, seed 1).
  - Verdict: PASS if the point estimate is at least 0.60.
- **H-HV-2 (association with human labels).**
  - Data: human consensus kinds.
  - Test: one-sided Fisher exact test that P(SPEC | DELIBERATE) > P(SPEC | ACCIDENTAL) at the item level, plus the repository-cluster bootstrap 95% CI of the risk difference.
  - PASS if p < 0.05 **and** the bootstrap CI excludes 0.
  - INSUFFICIENT if either arm has fewer than 10 items.
- **H-HV-3 (LLM validity).**
  - Claim: Cohen's κ between the human consensus kinds and the GPT final kinds is at least 0.60, on items where both are decided.
  - The Claude final kinds are reported as well.
- **Descriptive:**
  - human vs LLM confusion matrices;
  - precision of ACCIDENTAL → IMPL and DELIBERATE → SPEC under human kinds;
  - κ for `contract_specificity`;
  - per-sample breakdown.

## Threats (planned)
- The annotators read the same propositions as the LLM coders, which were written by a direction-aware miner. E8b, with direction-blind propositions, addresses this for the LLMs only.
- The sample size gives κ CIs of about ±0.1.
- The adjudicator could introduce bias. The adjudication sheet records the reasons, and adjudication never sees directions.
