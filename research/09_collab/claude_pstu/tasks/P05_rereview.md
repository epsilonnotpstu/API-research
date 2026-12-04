# Task P05: independent EMSE review of the revised journal manuscript

You are an experienced reviewer for Empirical Software Engineering (Springer), expert in empirical SE methodology, REST/OpenAPI testing, and LLM-based annotation. Working directory: the repository folder `research/`. You have not seen this work before.

## Read
- The manuscript: `10_paper/journal/manuscript/R1_emse.md`. Placeholders `[[PENDING-…]]` mark pre-registered studies still running (human validation, open-weight replication, contamination probes); judge the design of those studies from their plans (`10_paper/journal/human_validation/HV_PLAN.md`, `10_paper/journal/open_models/OM_PLAN.md`, `OM_DEVIATIONS.md`, `CONTAM_PLAN.md`), not their (absent) results.
- You may consult the evidence (read-only): `10_paper/journal/analysis/`, `08_experiments/**` plan/results/score files, to check claims. Do **not** read `10_paper/journal/REVIEW_*.md`, `AUDIT_P03.md`, `RESPONSE_MAP.md` or `DECISIONS.md` before writing your review (you must form an independent view). Do not open `08_experiments/_external/`.

## Write `10_paper/journal/manuscript/REVIEW_3_P05.md`
1. Summary of the paper (5–8 sentences).
2. Recommendation for EMSE (accept / minor / major / reject) **assuming the pending studies come out as pre-registered PASS**, and separately if they FAIL.
3. Major concerns (numbered; each with: the problem, why it matters, the concrete analysis or text change that would resolve it, and whether it can be done with existing data).
4. Minor concerns (numbered, with section references).
5. A ranked list: "the three things that most increase acceptance probability per unit of effort".
6. Presentation: structure, length (target 12–15k words), figures/tables that are missing or redundant.

Only create that one file. No git. Reply with your recommendation and the top-5 major concerns in one line each.
