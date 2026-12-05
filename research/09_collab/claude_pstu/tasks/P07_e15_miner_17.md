# P07 turn 17 (same chat): reach the §9 budget stop, then audit and report

Continue from ts rank 291 and py rank 338, with the same rules: ED5, ED6 and the patch-sha duplicate check.

1. Take each ecosystem to 1,500 decisions, about 235 more each. Complete the current round as §9 defines it, and record the stop with the script's mechanism.
2. When both ecosystems are stopped:
   - Run the no-cue audit (`nocue-next` / `nocue-screen` / `nocue-decide`) on the frozen 120-candidate sample.
   - Then run `report`.
3. If the usage limit is close, stop cleanly at a safe point. That means no open candidate and no half-written item, and the log must be updated.
4. Reply with counts only:
   - the final tally per ecosystem;
   - the stop states;
   - the audit result;
   - the report path;
   - any new deviation.
