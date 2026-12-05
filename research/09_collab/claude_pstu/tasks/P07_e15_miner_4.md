# P07 turn 4 (same chat): runbook step 5 (review)

The supervisor wrote **FREEZE F2** (`e15_pool_freeze.sha256`) and committed it.
- `pool_e15.json` stays git-ignored, under plan §11 extra pattern 1; its hash is in F2.
- Your transcripts (`logs/P07_*`) are already ignored in `09_collab/.gitignore`.

Now start **runbook step 5 [P07]**. Review one candidate at a time per ecosystem, with `review_e15.py`, exactly as the runbook and plan §9 describe.

Judgement rules:
- Accept only when the **parent** mismatch is established from the evidence.
- When unsure, reject with the most specific code.
- Reasons have at most 25 words.
- Never guess a direction. Record confidence honestly.

**Pacing:** this step is long. Work as far as you can in this turn: alternate ecosystems, and keep `key/P07_LOG.md` up to date. Stop cleanly between candidates, never with a half-decided candidate. If either of these happens first, stop and report progress so I can resume you in the same chat:
- you have made about 150 decisions in this turn;
- the context is getting heavy.

Do the no-cue audit and `report` only after both ecosystems have reached a stop state.

**Reply (counts only):** for each ecosystem, give:
- decisions so far;
- accepted items by direction count (SPEC/IMPL/BOTH; counts only, no item contents);
- the reject-code tally;
- the current `status`;
- any deviation.
