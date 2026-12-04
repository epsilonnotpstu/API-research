# P04 revision 1 (same chat): supervisor decisions → finalise E15 for freezing

Decisions on your open questions (reasons in brackets):
1. **Channel P: drop entirely** from E15 (budget; it was secondary; fewer moving parts). Remove it from plan, scripts, scorer, runbook and tests.
2. **Target: 60 SPEC+IMPL items per ecosystem** (protects the ACCIDENTAL arm); budget cap stays 1,500 final decisions per ecosystem.
3. **Blind roles: fresh-context Claude Sonnet subagents launched by the supervisor**, as in E14 (Codex unavailable until 2026-12-29). Add an optional, non-confirmatory second-family re-coding (K11/K12 by Codex or an open-weight model) if available later — descriptive only.
4. **Miner: a separate claude-pstu chat ("P07_e15_miner")**, which will never fill a blind role; blind roles are filled only by supervisor-launched subagents that have not seen keys or miner output. State this in the plan.
5. BOTH items count toward the 10-per-repository cap; BOTH cap 25 per ecosystem: **accepted**.
6. Fastify/Koa/Litestar out: **accepted**.
7. `prior_repos.txt`: the supervisor has written it at `08_experiments/E15_ecosystems/prior_repos.txt` (all repositories in earlier pools and the 36 journal repositories). Use it.
8. Ignore rules: the supervisor adds `E15_ecosystems/key/`, `E15_ecosystems/selection/raw*`, and `E2_labelling/e15_*/G*/` to `08_experiments/.gitignore`. Make sure every private/upstream-excerpt output path your scripts write is covered by these patterns (or list extra patterns needed).
9. ⚠️ points: clone location `E15_UPSTREAM = /run/media/afridi/Shared Data/api_research_upstream_e15` (NTFS drive with space); N = 25 repositories per ecosystem accepted. GitHub API: the miner will use the authenticated `gh api` CLI (rate limit 5,000 req/h core, 30 req/min search); make the scripts respect search rate limits with sleep/backoff and caching of raw responses under `selection/raw/`.

Then: re-run your tests, update `RUNBOOK_E15.md` so that every step is executable by the miner chat with `gh`/`git` and by the supervisor for freezes/blind roles, and change the plan status from DRAFT to "ready to freeze". Only edit files in `08_experiments/E15_ecosystems/`. No git. Reply with a summary of changes and the test result.
