# HV amendment 1: PROPOSAL, pending the project owner's approval (2026-12-05)

**Status.** Proposed by Claude (supervisor role) after an independent review (`../manuscript/REVIEW_3_P05.md`, M8). No human label exists yet. If the owner approves before annotation starts, this becomes a pre-data amendment: the kit is rebuilt and the plan is re-frozen with a new hash. If the owner does not approve, `HV_PLAN.md` stands unchanged.

## A1. Cue-free arm (about 2 extra hours per annotator)
- **What.** 24 additional items, coded by both annotators **after** the 120 main items. In these items the proposition shown is the **direction-blind, cue-free** one:
  - E8b writer for S1/S2 items;
  - E14 writer W3 for S3–S5 items.
- **Which items.** Only items whose blind proposition the matcher judged SAME. None of them is among the 120 main items or the 10 calibration items. The draw is stratified by sample and seeded (`"hv-cuefree-20261205"`).
- **Why.** The main arm shows the miner's propositions, which were written by someone who knew the direction. That is the paper's weakest link. This arm checks whether human kind judgements, and their association with direction, hold without the miner's wording.
- **Analysis (descriptive and secondary).**
  - A–B κ on the arm;
  - the kind × direction table with consensus kinds;
  - κ between human consensus kinds and E14/E8b LLM kinds.
- No PASS/FAIL verdict, because n = 24 is too small.

## A2. Hypothesis-blind adjudication and annotator-wise analyses
- **Problem.** The planned annotators (the owner and their supervisor) know the hypothesis. A disagreement settled by joint discussion could drift towards it.
- **Proposal, in order of preference:**
  - (a) A third person who knows REST/OpenAPI but is **not told the hypothesis** adjudicates disagreements, blind to direction. Instruction: "decide the kind from the material only".
  - (b) If no such person is available, joint discussion as planned, recorded as a limitation.
- **Added, in either case:** H-HV-2 (the association with human kinds) is additionally reported **per annotator** (A's kinds alone, B's kinds alone), with no adjudication involved. These are secondary analyses, reported next to the consensus result.

## What the owner needs to decide
1. Approve A1 (24 extra items): yes or no.
2. For A2: is a hypothesis-blind third person available, (a), or should it be joint discussion, (b)?
