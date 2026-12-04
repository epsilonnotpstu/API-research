# HV amendment 1: DECISION (pre-data; approved by the project owner on 2026-12-05)

The proposal is in `HV_AMENDMENT_1_PROPOSAL.md`. No human label existed when this amendment was made.

## A1. Cue-free arm: APPROVED and implemented
- **Builder:** `build_cuefree.py` added 24 items, `F01`–`F24`, to `kit/`.
- **Eligible pool:** SPEC/IMPL items outside the main 120 and the calibration 10, whose direction-blind proposition has primary match SAME and no E14 banned cue. Per sample: X 11, W 7, V 6, U 6, Q 17.
- **Allocation:** X 6, W 3, V 3, U 3, Q 9.
- **Key:** `key/hv_cuefree_key.csv`.
- **Scorer:** `score_hv_cuefree.py`, descriptive only, run once after `annotator_*_cuefree.csv` and `adjudication_cuefree.csv` are frozen together with the main sheets.
- **Guide:** a new section was appended to `ANNOTATOR_GUIDE.md`.
- **Caveat:** for X/W items the blind writer (E8/E8b) worked without E14's wording ban. Only cue-free propositions were admitted, by the regex.

## A2. Adjudication: JOINT DISCUSSION between the two annotators (option b), for now
- The owner and their supervisor will settle disagreements by discussion. ⚑ **FLAG:** the owner asked to be reminded of this decision when annotation starts. It may be revisited (option a, a hypothesis-blind third person) at that time.
- **Limitation for the paper:** both annotators know the hypothesis, and adjudication is not hypothesis-blind.
- **Mitigation (adopted):** H-HV-2 is also reported per annotator (A's kinds alone, B's kinds alone), with no adjudication involved. These are secondary analyses. `score_hv.py` stays frozen; the per-annotator tables will be produced by a small separate script at scoring time, using H-HV-2's frozen test.

## Freeze
`hv_amendment1_freeze.sha256` covers this file, `build_cuefree.py`, `score_hv_cuefree.py`, `ANNOTATOR_GUIDE.md` and `kit/cuefree_items.csv`. The original `hv_plan_freeze.sha256` stays as the record of the plan before the amendment; the guide's hash there now differs because of the appended section only.
