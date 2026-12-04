# Task P04: WP7 (new ecosystems: TypeScript/NestJS and Python/FastAPI) — pre-registration draft and mining scripts (no mining run)

You are a research assistant; working directory is the repository folder `research/`. A supervisor (another Claude instance) reviews and freezes your output.

## Background
The R1 study mined real contract-alignment fixes from Java/Kotlin/Go REST services and found that divergence *kind* (deliberate vs accidental), coded blind from the parent state, predicts whether developers repair the OpenAPI contract (SPEC) or the implementation (IMPL). Journal reviewers want **generalisation to other ecosystems**. WP7 in `10_paper/journal/JOURNAL_PLAN_BN.md` (Bengali) targets ~100 new items from TypeScript (NestJS, Express + swagger) and Python (FastAPI, Flask/connexion, Django REST framework + drf-spectacular) under the same frozen protocol.

Read first:
- `08_experiments/E7_mining/README.md`, `t50_repo_selection/SELECTION.md`, and the T50/T50b mining code (`mine3.py`, `build_t50.py`, `build_t50b.py`, `finalize_t50*.py`, `audit_t50*.py`, `report_t50*.py`) and `08_experiments/E13_newrepos/` plan/results — this is the most recent, fully mechanical repository selection + mining round to imitate.
- `08_experiments/E14_blindall/E14_PLAN.md` (current direction-blind writer → matcher → coder design; WP7 should use it from the start so no miner-written proposition is ever coded).
- `10_paper/journal/analysis/selection_output.txt` (selection funnel issues the reviewers raised).

## What to produce (all new files under `08_experiments/E15_ecosystems/`)
1. `E15_PLAN.md` — pre-registration draft: repository selection rule (mechanical, seeded; GitHub search queries per ecosystem; licence filter; activity thresholds; how contracts are detected — committed `openapi.*`/`swagger.*` files vs code-generated specs, and how code-first frameworks like FastAPI, where the spec is generated from code, are handled: decide and justify whether they are in scope, since there SPEC-direction fixes may be impossible by construction), candidate detection (commits touching both a contract and handler code within a window, or contract-only/code-only commits that reference each other), reviewer decision rubric including how BOTH_CHANGED is recorded (not silently excluded), item package layout identical to earlier rounds, the E14-style blind pipeline, hypotheses (H-E15-1 primary association with the same Fisher + cluster-bootstrap rule and minimum arm size; per-ecosystem descriptives), stopping rule and budget, and a power note (what effect size is detectable with ~100 items given the earlier base rates).
2. `select_repos.py`, `mine_e15.py`, `build_e15.py` — adapted from the T50 code, parameterised for the two ecosystems, stdlib + `gh`/`git` subprocess calls as in the originals. **Do not execute anything that contacts the network.** Write unit tests with offline fixtures (`test_e15.py`) and run them with `/usr/bin/python3 -I -B`.
3. `RUNBOOK_E15.md` — exact commands the supervisor will run, in order, with expected outputs and freeze points.

## Rules
- Create files only under `08_experiments/E15_ecosystems/`. Do not modify existing files. Do not run git, gh, curl, or any network command. Do not open `08_experiments/_external/` or any `key/` directory.
- Mark every assumption you could not verify with ⚠️.
- Reply with a short summary and open design questions for the supervisor. This chat will be continued for revisions.
