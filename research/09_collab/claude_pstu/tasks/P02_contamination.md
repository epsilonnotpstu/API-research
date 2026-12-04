# Task P02: contamination (memorisation) check for the open-weight replication, plan + script (not run)

You are a research assistant; working directory is the repository folder `research/`. A supervisor (another Claude instance) reviews and freezes your output; the project owner is a human researcher.

## Background
`10_paper/journal/open_models/` holds a pre-registered open-weight LLM replication (read `OM_PLAN.md`, `run_kind_coder.py`, `score_om.py`, `make_colab_bundle.py`, `R1_open_models_colab.ipynb`). Open models (Qwen2.5, Llama-3.x, Gemma-2 via Ollama's OpenAI-compatible endpoint on Google Colab) code the "divergence kind" of 222 items; each item is a real OpenAPI-contract-vs-implementation divergence from a public GitHub repository, later repaired by either changing the spec (SPEC) or the code (IMPL). Item metadata: `10_paper/journal/analysis/items.csv` (columns include sample, item_id, repo, fix_commit, direction, proposition).

Journal Reviewer 2 (`10_paper/journal/REVIEW_2_independent.md`) asks whether models may have **memorised** these public repositories or fix commits, which could let them infer the repair direction rather than reason from the parent-state files.

## What to build
1. `10_paper/journal/open_models/CONTAM_PLAN.md`: a short pre-registration (hypotheses, α, decision rules, interpretation) for a contamination check that can run with the same Ollama models on Colab. Suggested probes (improve if you can, justify choices):
   - **P-dir (direction guess without material):** give only repo name + endpoint/operation + the neutral proposition (no files), ask "was this later fixed in the spec or in the code?". If accuracy is well above the base rate (majority-class), models carry outside knowledge. Pre-register a binomial test vs the majority-class rate, and also test whether coded kind effect survives when restricting to items the model could NOT guess.
   - **P-commit (fix recall):** give repo + parent-commit context and ask the model to state the fix commit message or the changed file; score by a mechanical overlap measure against the real fix commit subject (you need the commit subject: plan how the supervisor can fetch it with `git`/GitHub API offline later; do not fetch it yourself now) or against the actually changed file path (derivable from item packages if present).
   - Keep everything mechanical and frozen; no human judgement at scoring time.
2. `10_paper/journal/open_models/run_contam.py`: stdlib-only (urllib), same calling conventions as `run_kind_coder.py` (OpenAI-compatible base URL, temperature 0, seed, resumable, CSV outputs under `outputs/contam_<CODER>.csv`). Inputs must never include the direction column.
3. `10_paper/journal/open_models/score_contam.py` + `test_score_contam.py` (synthetic fixtures; run the tests with `/usr/bin/python3 -I -B`).
4. A ready-to-paste Colab cell block in `CONTAM_COLAB_CELLS.md` that runs after the existing notebook's setup cells (reuses `$OM`, `$L1`, `$L2`).

## Rules
- Do not modify existing files (`OM_PLAN.md`, `run_kind_coder.py`, `score_om.py`, the notebook, freezes). Only create the new files listed above.
- Do not run git, do not access the network except web search for methodology references (cite any you use in the plan with URL), do not open anything under `08_experiments/_external/`.
- Do not open key files under `08_experiments/E7_mining/key/` (the direction is in `items.csv` already; your run script must drop it).
- Reply with a short summary when done (files, test result, open questions). This chat will be continued for revisions.
