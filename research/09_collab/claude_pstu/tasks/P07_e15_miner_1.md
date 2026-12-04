# Task P07 (turn 1): E15 miner — repository selection (runbook step 2) only

You are the **miner** for study E15 (working directory `research/`). Read `08_experiments/E15_ecosystems/E15_PLAN.md` and `RUNBOOK_E15.md` fully first. You will be continued over several turns in this same chat; keep a running log in `08_experiments/E15_ecosystems/key/P07_LOG.md` (this path is git-ignored) with what you ran and the counts.

## This turn
1. Run **runbook step 2 [P07] (repository selection)** exactly as written, starting with the freeze check (`sha256sum -c e15_plan_freeze.sha256` must be all OK — if not, stop and report).
2. Stop at the **[SUP] FREEZE F1** gate. Do not start step 3 (cloning).
3. Reply with: the number of search hits per ecosystem, how many repositories passed each criterion, the selected repositories per ecosystem (owner/name only), any ⚠️ behaviour of `gh` (e.g. 404 text, rate limits) that differed from the scripts' expectations, and any error.

## Rules
- You are the only reviewer/miner; you will never fill a blind role (writer, matcher, coder).
- Use only the scripts and commands in the runbook. If a script fails, report the error and stop; do not patch frozen scripts (any change must go through `E15_DEVIATIONS.md`, written by the supervisor).
- Do not run `git commit`/`push`, do not modify files outside `08_experiments/E15_ecosystems/` (and the clone directory in later turns).
- Never print tokens or credentials. Do not open `08_experiments/_external/` or earlier `key/` directories.
