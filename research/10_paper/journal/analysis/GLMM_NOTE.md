# WP3: mixed-effects models, interpretation note (2026-12-05)

- **`glmm.R`, the planned model** (random intercepts for repository and fix cluster; output in `glmm_output.txt`), is **degenerate**.
  - The fix-cluster SD is about 49 on the logit scale, and the odds ratios reach about 10^11.
  - Cause: repair direction is a fix-level attribute. In this corpus no fix has items with mixed directions (0 of 147), so the fix-cluster intercept separates the outcome almost perfectly. The maximum-likelihood odds ratios have no meaning.
- **`glmm_blme.R`, a post-hoc remedy** (output in `glmm_blme_output.txt`). It adds weakly informative normal priors on the fixed effects (sd 2.5; intercept sd 10) through `blme::bglmer`.
  - The item-level model with the cluster intercept is still degenerate, for the same structural reason.
  - **Fix-level model (recommended for the paper):** one row per fix, majority kind (no ties), repository random intercept, sample as a fixed effect.
    - GPT kinds: 71/92 deliberate fixes were SPEC vs 4/55 accidental fixes; OR 103.8, 95% Wald CI [22.2, 485.5].
    - Claude kinds: 72/90 vs 2/54; OR 190.6 [35.1, 1034.9].
  - Item level with a repository intercept only: OR 267.8 [52.8, 1359.5] for GPT and 584.9 [100.7, 3397] for Claude.
- **Reading.** Model-based estimates agree in direction and significance with the random-effects meta-analysis (OR 40 [15, 109]) and the cluster bootstrap. They are larger because the accidental arm is near-separated: very few accidental fixes went to the spec.
- **Recommendation.** Keep the meta-analysis and the cluster bootstrap as the primary summary. Report the penalised fix-level GLMM as a model-based robustness check, and report the planned GLMM's degeneracy and its cause openly.
