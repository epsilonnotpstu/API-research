# OM plan: open-weight LLM replication of divergence-kind coding (journal extension of R1)

Pre-registered by Claude (supervisor-delegated) on 2026-12-03, before any open-model run. This plan, `run_kind_coder.py` and `score_om.py` are hash-frozen in `om_plan_freeze.sha256`. The outputs are frozen before `score_om.py` runs once.

## Why
- All R1 coders are proprietary models, and their versions change. A journal will value a replication with open-weight models that anyone can re-run.
- Such models are also a third model family.

## Design
- **Items.** The 222 confirmatory items (`../analysis/items.csv`, direction SPEC or IMPL).
- **Material and task.** The same material and the same task text (`divergence_kind` and `contract_specificity` sections of `TASK_CODE.md`) that the GPT and Claude coders saw. The coders are blind to direction and to all other codes.
- **Primary pair (cross-model).**
  - O1 = Qwen2.5-72B-Instruct (or the largest Qwen instruct model that fits);
  - O2 = Llama-3.3-70B-Instruct.
  - Both run with prompt variant a, temperature 0 and seed 20261203.
- **Fallback (if VRAM below 48 GB).**
  - O1 = Qwen2.5-32B-Instruct;
  - O2 = a second 30B-class instruct model, such as Gemma-2-27B-it or Mistral-Small-24B.
  - The models actually used are recorded in the output files (`model` column).
- **Secondary pair (prompt robustness).** O3/O4 = O1's model with prompt variants a and b.
- **Context.** The first 60,000 characters of contract and implementation files, with line numbers, in the order contract then implementation.

## Hypotheses (α = 0.05)
- **H-OM-1.**
  - Claim: with the primary pair's final kinds (agreement, else UNCLEAR), P(SPEC | DELIBERATE) > P(SPEC | ACCIDENTAL).
  - Test: one-sided Fisher exact test p < 0.05, and the repository-cluster bootstrap 95% CI of the risk difference excludes 0.
  - INSUFFICIENT if either arm has fewer than 10 items.
- **H-OM-2.** Cohen's κ between the primary pair's final kinds and the GPT final kinds is at least 0.60, on items both decided. The Claude final kinds are reported as well.
- **Descriptive:**
  - within-pair κ;
  - parse failures;
  - secondary-pair results.

## Threats
- Context truncation for large items.
- Quantisation effects. The quantisation level is recorded in the run notes.
- The open models may have seen the upstream repositories during training. The same applies to the proprietary coders.
