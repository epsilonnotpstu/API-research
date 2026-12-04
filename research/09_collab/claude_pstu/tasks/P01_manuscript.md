# Task P01: R1 journal manuscript for Empirical Software Engineering (Springer), first full draft

You are a co-author-assistant on a research project. Your working directory is the repository folder `research/`. Another Claude instance (the "supervisor") assigns tasks and reviews your output. The project owner is the human researcher. Write in English (the manuscript).

## Goal
Turn the conference-style paper `10_paper/R1_draft.md` (about 6,000 words; submitted-style, ICSME format) into a **journal manuscript for EMSE**, about **12,000–15,000 words**, that answers the two journal reviews. Output Markdown first (the supervisor will convert to svjour3 LaTeX later).

## Read first (in this order)
1. `10_paper/R1_draft.md`: current paper.
2. `10_paper/journal/REVIEW_1_claude.md` and `10_paper/journal/REVIEW_2_independent.md`: the two journal reviews. Every major point must be addressed in the manuscript or explicitly listed as a limitation.
3. `10_paper/journal/JOURNAL_PLAN_BN.md` (Bengali): work-package plan and status.
4. New evidence (all must be integrated; numbers must be copied exactly from these files):
   - `10_paper/journal/analysis/reanalysis_output.txt` (random-effects meta-analysis, MH, cluster bootstrap, trivial error-mention baseline) and `reanalysis.py`, `build_dataset.py`;
   - `10_paper/journal/analysis/leakage_check_output.txt`;
   - `10_paper/journal/analysis/selection_output.txt`;
   - `08_experiments/E14_blindall/E14_PLAN.md`, `E14_RESULTS.md`, `e14_score_output.txt`, `e14_posthoc_output.txt` (new confirmatory study, direction-blind cue-free propositions);
   - `08_experiments/E8_blindprop/` (earlier direction-blind replication for E7/T47);
   - `10_paper/journal/human_validation/HV_PLAN.md` (human validation is pre-registered but NOT yet done);
   - `10_paper/journal/open_models/OM_PLAN.md` (open-weight replication, running now; results NOT yet available);
   - `08_experiments/R1_FINDINGS_SYNTHESIS.md` and the per-experiment plan/results files referenced from the draft, when you need detail.

## Required structure (EMSE-style)
1. Abstract (structured: Context, Objective, Method, Results, Conclusion; ≤ 300 words).
2. Introduction, with explicit contributions list.
3. Background and running example.
4. Related work: substantially stronger than the draft (spec–implementation inconsistency detection, REST/OpenAPI testing tools such as Schemathesis, EvoMaster, RESTler, oracle problem, bug-vs-spec blame/triage, LLM-as-annotator validity, leakage/contamination in LLM evaluation). You may use web search to find real papers; **cite only papers you have verified exist** (title, authors, venue, year), and list each new reference with its DOI or URL in a separate file `10_paper/journal/manuscript/NEW_REFERENCES.md` so the supervisor can verify. Existing keys in `10_paper/references.bib` may be reused.
5. Study design as three phases: exploratory (early E-experiments) → confirmatory (pre-registered samples) → robustness/generalisation (E8b, E14, re-analysis, selection analysis, open models, human validation). One overview figure described in text (give a figure spec in a fenced block: boxes and arrows).
6. Research questions: keep the draft's RQs but sharpen them; add an RQ or sub-RQ on robustness (leakage, model family, statistics).
7. Results per RQ. Primary statistics = random-effects meta-analysis over independent samples + repository-cluster bootstrap; per-sample Fisher tests as secondary. Report E14 as the leakage control. Report the trivial baseline.
8. Discussion: implications for tool builders and for researchers; when the kind rule fails.
9. Threats to validity (construct, internal, external, conclusion), including: single-model-family roles in E14, LLM labels without human ground truth (pending), selection (BOTH_CHANGED excluded; numbers from selection_output), overlapping samples, contamination/memorisation (open-model check pending).
10. Conclusion. Data availability statement (replication archive; upstream excerpts licence-gated).
- Move the long experiment-ID inventory (E1–E14, T42–T50) into an **Appendix** table; the main text should use phase/study names, not lab-notebook IDs.

## Hard rules
- **Never invent a number.** Every number must be traceable to a file above. After the manuscript, write `10_paper/journal/manuscript/NUMBER_TRACE.md`: a table of every numeric claim → source file (and line or label).
- For pending work (human validation, open-model replication) write clearly marked placeholders like `[[PENDING-HV: κ A–B]]`, `[[PENDING-OM: ...]]`; do not guess results.
- Mark post-hoc analyses as post-hoc.
- Do not modify any file outside `10_paper/journal/manuscript/`. Do not run git. Do not open anything under `_external/`.
- Do not copy upstream source-code excerpts into the manuscript beyond short identifiers.
- Keep the authors' block as `[[AUTHORS]]` (anonymous).

## Output
- `10_paper/journal/manuscript/R1_emse.md` (the manuscript)
- `10_paper/journal/manuscript/NUMBER_TRACE.md`
- `10_paper/journal/manuscript/NEW_REFERENCES.md`
- `10_paper/journal/manuscript/RESPONSE_MAP.md`: table mapping each major review point (R1-M1…, R2-…) to the manuscript section that answers it, or "limitation".

When finished, reply with a short summary (word count, sections, open placeholders, anything you could not verify). This chat will be continued later for revisions, so keep notes of your decisions in `10_paper/journal/manuscript/DECISIONS.md`.
