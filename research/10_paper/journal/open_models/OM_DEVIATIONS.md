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

## D2 (2026-12-05, runtime change during the O3 run; no scoring done)
- **What happened:**
  - The first Colab runtime lost its Drive mount and then hit the account's GPU usage limit.
  - O1 and O2 had already finished: 222/222 codes each, with 222 complete raw JSON lines each, all unique item ids.
  - O3 stopped after 24 codes and 23 raw lines.
  - O4 never started (`FileExistsError` on the outputs link).
  - The contamination probes never started.
- **Handling:**
  - The partial O3 files are moved, unused, to `R1_open/aborted_O3_runtime1/` and kept for disclosure.
  - O3 restarts from item 1 on a new Colab runtime (another account, also a T4 with the same Ollama version and model tags), followed by O4 and the contamination probes O1 and O2.
  - O1 and O2 are not rerun.
- **Integrity:**
  - Both freeze files (`om_plan_freeze.sha256`, `contam_plan_freeze.sha256`) were re-verified OK on the new runtime.
  - Outputs are now written to local disk and copied to Drive every 2 minutes, so another Drive drop cannot interrupt a run.
- **Consequence:** the O1/O2 pair and the O3/O4 pair each come from a single runtime, but the two pairs come from different runtimes. Every within-pair statistic is unaffected.
- **Addendum (runtime 2 set-up, 2026-12-05 ~01:20 UTC):**
  - The first replacement runtime had no GPU. It was stopped after 1 O3 item: X01 had an empty response (`parse_ok=False`). That row was deleted and has not been used.
  - The runtime that is actually used is a T4 under a different Google account.
    - The bundle was uploaded directly to `/content/`. Its sha256 is `9d7bcbbd…`, identical to the repo copy.
    - The contamination files came from repo commit 7fa2053.
    - Both freeze files verified OK.
    - Ollama 0.40.21 reports `library=CUDA` (Tesla T4).
  - The runner checks that a GPU was detected before it starts.
  - O3 starts from item 1.
  - Outputs are written to `/content/om_outputs` and copied to that account's Drive (`R1_open/outputs`) every 2 minutes.
