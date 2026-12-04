# P01 revision 2 (same chat): integrate Review 3 and the new post-hoc analyses

A third, independent reviewer wrote `10_paper/journal/manuscript/REVIEW_3_P05.md` (major revision, leaning positive). New evidence now exists:
- `10_paper/journal/analysis/INCREMENTAL_NOTE.md`, `incremental_output.txt`, `type_taxonomy.csv`, `counterexamples.csv` (post hoc: kind beyond type — MH OR 48.7 [16.7, 141.7], log-loss gain +0.23 [0.12, 0.34]; beyond the forced-choice LLM — not demonstrable, the 9 kind-right/LLM-wrong items are one fix; pooled repository bootstrap across samples RD 0.733 [0.611, 0.840], fix-level 0.699 [0.567, 0.812]; counter-example analysis).
- `10_paper/journal/fixmeta/FIXMETA_NOTE.md`, `coverage_output.txt` (post hoc: mechanical direction-key check 140 agree / 40 ambiguous / 0 contradict on 180 items; package coverage shows no kind difference within the IMPL arm; package sizes similar across direction × kind).
- `08_experiments/E15_ecosystems/E15_PLAN.md` (planned TypeScript/Python replication; mention as ongoing/future work only, no results).

## Do
1. Address each major and minor concern of Review 3 in the manuscript, or record why not in `DECISIONS.md` ("Review 3 responses" table). In particular:
   - Make the **pooled repository-bootstrap risk difference** the headline interval (abstract, results); keep the DL meta-analysis as secondary; drop or de-emphasise I² = 0 and lead with RD rather than OR.
   - Add an **incremental-validity** subsection (kind beyond type; kind vs the forced-choice LLM — report honestly that kind does not demonstrably add to the LLM's guess and reframe: kind *explains* what an LLM's guess tracks; adjust title/claims accordingly — propose a revised title).
   - Add the **direction-key check and package-coverage** results to threats/robustness (M1, M3.1); keep the 40 ambiguous items as a limitation.
   - Reframe M5: accidental → code is close to expected; the content is the deliberate arm's 0.81 SPEC rate and its variation by type (100% for route/enum/auth/required, ~50% for status/parameter); add the counter-example analysis.
   - Contamination: note the planned probes test the open models, not the GPT/Claude coders; the post-release split (fixes after the models' release dates) is the main control — say there are enough post-release items to run it (81 of 222 SPEC/IMPL items have fixes after 2024-09-19; source `10_paper/journal/fixmeta/fix_meta.csv`) without reporting any result.
   - Human validation: the supervisor will propose two amendments to the HV plan (a small cue-free arm; hypothesis-blind adjudication) to the project owner; write them as "planned amendment, pending approval" with a placeholder, not as done.
2. **Length:** bring sections 1–12 to ≤ 14,000 words (Review 3 §6 suggests cuts: shrink RQ1 to a motivating paragraph + appendix, move §1.4 and §6.5 to appendix/cover letter). Keep everything traceable.
3. Update `NUMBER_TRACE.md`, `RESPONSE_MAP.md` (add Review 3 rows), `DECISIONS.md`.
4. Same hard rules. Reply with: changes made, disputed points, new title, word counts.
