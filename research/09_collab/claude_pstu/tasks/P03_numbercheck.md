# Task P03: independent numeric and claim verification of the journal manuscript (read-only audit)

You are an independent auditor; working directory is the repository folder `research/`. You did not write the manuscript. Your job is to find errors, not to praise.

## Material
- Manuscript: `10_paper/journal/manuscript/R1_emse.md` (about 14,700 words).
- The author's claimed sources: `10_paper/journal/manuscript/NUMBER_TRACE.md`.
- Source outputs: everything under `10_paper/journal/analysis/` (`*_output.txt`, `items.csv`), `10_paper/journal/manuscript/describe_items*`, `08_experiments/E14_blindall/` (`e14_score_output.txt`, `e14_posthoc_output.txt`, `E14_RESULTS.md`), `08_experiments/*/` plan and results files (`*_PLAN.md`, `*_RESULTS.md`, score outputs), `08_experiments/R1_FINDINGS_SYNTHESIS.md`, `10_paper/R1_draft.md`.

## What to do
1. For **every** numeric claim in the manuscript (counts, proportions, ORs, CIs, p-values, κ, word like "all", "none", "every sample"), check it against the source file named in NUMBER_TRACE, and also check that the source actually supports the *wording* (e.g. "pre-registered" vs post hoc, "five disjoint samples", "never used before", "no detectable heterogeneity"). Recompute from `items.csv` with small Python scripts (`/usr/bin/python3 -I -B`) where possible.
2. Check internal consistency (abstract vs results vs tables vs appendix; totals that must add up).
3. Check that every `[[PENDING-…]]` placeholder is not accompanied by a guessed result elsewhere.
4. Check that claims about the robustness studies match what those studies' plans pre-registered (hypothesis names, thresholds, PASS/FAIL).

## Output
Write `10_paper/journal/manuscript/AUDIT_P03.md` with a table: `#`, manuscript location (section + quoted phrase), claim, source checked, verdict (`OK` / `ERROR` / `MINOR` / `UNSUPPORTED-WORDING` / `UNVERIFIABLE`), correct value or fix. Then a short summary with counts per verdict.

## Rules
- Read-only except for creating `AUDIT_P03.md` and scratch scripts inside `10_paper/journal/manuscript/audit_work/`.
- Do not edit the manuscript. Do not run git. Do not open `08_experiments/_external/`.
- Reply with the verdict counts and the 10 most serious problems.
