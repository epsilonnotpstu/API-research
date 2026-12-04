# OM deviations log (append-only)

## D1 (2026-12-05, before any coder output): fallback below the pre-registered fallback tier
- **Hardware.** Free Google Colab T4 GPU (15 GB VRAM, 12 GB RAM). The plan's primary pair (70B class, ≥ 48 GB) does not fit, and neither does its fallback pair (32B class, 24 GB).
- **Models used:**
  - O1 = `qwen2.5:14b-instruct`, the Ollama default quantisation (Q4_K_M);
  - O2 = `llama3.1:8b-instruct-q8_0`.
  - O3 and O4 = O1's model, with prompt variants a and b.
  - Each model runs through an Ollama Modelfile variant with `num_ctx 16384` and `temperature 0`.
- **Context budget.** `--ctx-chars 45000` instead of the plan's 60,000, to fit the 16k-token window.
- **What does not change:** items, task text, the scorer, hypotheses and decision rules. `om_plan_freeze.sha256` was verified OK on Colab before the runs.
- **Consequence.** These are smaller models than planned. A FAIL or INSUFFICIENT result may reflect model capacity, not the absence of the effect. The paper must report it that way. A 32B or 70B run on an L4, an A100 or the faculty PC remains the stronger test.
- Ollama version: 0.40.21.
