# Incremental validity, pooled clustering, counter-examples (POST HOC)

Responds to REVIEW_3_P05 M2, M4 and M5. All analyses here are **post hoc and not pre-registered**. They use existing data only.
Script: `incremental.py` (stdlib only, seed 1). Output: `incremental_output.txt`. Inputs: `items.csv`, `type_taxonomy.csv`, the forced-choice labels F1/F3/F4 and the E14 K7/K8 kinds.
GPT final kinds are primary and Claude final kinds are the check. Item counts: 219 items have a decided GPT kind and direction, and 212 have a decided Claude kind and direction.

## 1. Does kind add anything beyond the divergence type? Yes, clearly.

- **Taxonomy.** `type_taxonomy.csv` maps the miner's 67 `mismatch_type` labels to 9 coarse types: STATUS, RESP_SCHEMA, ENUM, REQUIRED_OPTIONAL, REQ_BODY_VALIDATION, PARAM_NAME_LOCATION, ROUTE_METHOD, AUTH_SCOPE and OTHER.
  - The mapping was written from the label text only. Direction was not tabulated by type until after the file existed (honour system).
  - **Disclosure:** the analyst had already read the review's M2. M2 states the direction of 7 fine labels, so the taxonomy is not fully blind. Those labels were placed by name; for example, `resource_scope` went with the other `*scope` labels.
- **Kind within type (GPT kinds).**
  - Mantel–Haenszel OR stratified by type: **48.7 [16.7, 141.7]**, against a crude OR of 45.4. The MH risk difference is 0.70.
  - The exact stratified test gives p ≈ 7e-23.
  - With a pooled repository bootstrap, the MH RD interval is [0.54, 0.81].
  - Dropping one repository at a time leaves the OR at 39 or above.
  - Stratifying by the 67 fine labels (13 informative strata): MH OR 52.9 [7.3, 383] and RD 0.53.
  - With Claude kinds the effect is stronger: MH OR 223.
- **Prediction (leave-one-out, smoothed lookup, GPT kinds).** Lower log-loss is better.

  | model | accuracy | log-loss |
  |---|---|---|
  | coarse type | 0.689 | 0.629 |
  | fine `mismatch_type` | 0.785 | 0.475 |
  | kind | 0.849 | 0.423 |
  | type + kind (naive Bayes) | 0.840 | 0.397 |
  | fine + kind (naive Bayes) | 0.836 | 0.344 |

  - Kind given coarse type improves log-loss by **+0.23 [0.12, 0.34]** (repository bootstrap).
  - Kind given the fine label improves log-loss by **+0.07 [0.02, 0.12]**. The accuracy gain, +0.04, has an interval that includes 0.
  - Type given kind adds nothing reliable: +0.04 [−0.02, +0.09].
  - So kind subsumes type, and type does not subsume kind.
  - The cell model "type+kind (cell→type)" has lower accuracy (0.776) because of shrinkage in small cells. Its log-loss (0.387) is the fairer metric.
- **Per-type pattern (relevant to M5).** The deliberate arm's SPEC rate differs by type:
  - 100% for ROUTE_METHOD, ENUM, AUTH_SCOPE and REQUIRED_OPTIONAL (0 counter-examples in 38 items);
  - 81% for RESP_SCHEMA;
  - about 50% for STATUS and PARAM_NAME_LOCATION.
- **Caveats.**
  - `mismatch_type` was written by the miner, who knew the direction. Any leakage there favours type, not kind.
  - In ROUTE_METHOD every item is DELIBERATE and SPEC, so kind and type cannot be separated within that type.

## 2. Does kind add anything beyond the forced-choice LLM's direction guess? Not demonstrably.

These analyses use S3–S5: V, U and Q, 134 items. On V, F2 is identical to F1, so it adds no check.

- **Agreement between the kind rule and the LLM:**
  - U: 36/36;
  - Q: 54/61, with the LLM right on all 7 disagreements;
  - V: 22/37.
- **Within LLM strata (GPT kinds).**

  | LLM says | DELIBERATE → SPEC | ACCIDENTAL → SPEC |
  |---|---|---|
  | SPEC | 60/65 | 3/3 |
  | IMPL | 9/19 | 3/47 |

  - When the LLM says SPEC, there are only 3 ACCIDENTAL items, so that stratum cannot test anything.
  - Across the two strata: MH OR 8.9 [2.5, 31.1], exact p = 0.001.
- **The residual comes from one fix commit.** All 9 cases where kind was right and the LLM was wrong are one fix commit, `rhsm-subscriptions` V_E10:P2C11972.
  - Without that repository, the LLM-IMPL stratum is DELIBERATE 0/9 SPEC against ACCIDENTAL 3/47. That is no association.
  - At fix level the MH OR is 1.4 [0.1, 15.5], p = 0.59.
  - Disagreements: kind right on 9 items (1 fix), LLM right on 13 items (10 fixes). McNemar p = 0.52.
- **Prediction (leave-one-out):**
  - LLM alone: accuracy 0.873, log-loss 0.382.
  - LLM + kind: accuracy 0.873, log-loss 0.338.
  - Log-loss gain from adding kind: +0.04 [−0.06, +0.17].
  - The LLM is not reliably better than kind either: +0.11 [−0.03, +0.26].
  - Claude kinds give the same picture, with a gain of +0.08 [−0.07, +0.26].
- **Honest reading.** On this data, kind and the forced-choice LLM guess are near-redundant. Kind is best presented as an interpretable account of *what* the LLM's direction guess tracks: intended behaviour versus oversight. It is not information the LLM misses. These are 134 items and only about 86 fixes, so a modest incremental effect cannot be ruled out. It cannot be shown either.

## 3. Repository bootstrap pooled across samples (M4)

36 repositories, 13 of them in more than one sample. 10,000 resamples, seed 1. A repository that is resampled brings its items from every sample. No fix commit occurs in more than one sample.

| kinds | level | RD [95%] | OR Haldane [95%] |
|---|---|---|---|
| GPT | item | 0.733 [0.611, 0.840] | 45.4 [18.4, 247] |
| GPT | fix | 0.699 [0.567, 0.812] | 38.1 [14.9, 170] |
| Claude | item | 0.828 [0.721, 0.915] | 168 [53, 1359] |
| Claude | fix | 0.763 [0.627, 0.880] | 82 [25, 682] |
| E14 (J3 = SAME) | item | 0.655 [0.374, 0.860] | 21.9 [4.8, 259] |
| E14 (J3 = SAME) | fix | 0.663 [0.407, 0.853] | 23.0 [5.5, 189] |

- The within-sample bootstrap gave GPT RD [0.618, 0.833]. Pooling barely widens the RD interval, so the overlap between samples matters little for the RD.
- The OR is unstable. The upper bound of 247 is well above DerSimonian–Laird's 109. An MH OR stratified by sample is infinite in 14% (GPT) and 39% (Claude) of resamples.
- **Recommendation:** make the pooled-repository-bootstrap RD the primary interval, report the OR second, and drop I².
- An MH OR with a cluster-robust variance was not implemented separately. The pooled bootstrap of the MH statistics is reported instead, and its OR upper bound is unbounded.

## 4. Counter-examples (M5): `counterexamples.csv`

- **DELIBERATE → IMPL: 27 of 145 items**, in 21 fixes and 15 repositories.
  - By type: STATUS 7/15, PARAM_NAME_LOCATION 6/12, RESP_SCHEMA 11/59, OTHER 2/4, REQ_BODY_VALIDATION 1/17. None in ROUTE, ENUM, AUTH or REQUIRED.
  - Contract kind is not distinctive: spec_file 12/54, openapi 8/50, annotations 5/34.
  - Repositories with the most: flagr (4), basyx (3), open-banking-gateway (3).
  - The Claude coders disagree on 7 of the 27 (4 ACCIDENTAL, 3 UNCLEAR).
- **ACCIDENTAL → SPEC: 6 of 74 items**, in 4 fixes and 4 repositories: kratos ×2, harbor ×2, dockstore, answer.
  - Claude agrees with ACCIDENTAL on only 2 of the 6.
  - The miner's confidence is 2 on 5 of the 6, so key error is plausible (M3).
- The ACCIDENTAL → IMPL arm is 68/74, as expected almost by construction. The informative content is:
  - the deliberate arm (0.81 SPEC overall, 0.50–1.00 depending on type);
  - the type-specific pattern of exceptions: intent loses to the contract mostly for status codes, parameter naming and location, and response shapes.
- The descriptions in the CSV are the miner's propositions, truncated mechanically. No new kind judgements were made.

## Bottom line for the manuscript

1. Kind carries clear information beyond an obvious divergence type, including the miner's fine labels.
2. Kind does **not** demonstrably carry information beyond a forced-choice LLM's direction guess. The only apparent residual is a single fix commit. Frame kind as explaining what the LLM's guess tracks, not as an independent predictor that beats it. This also supports the reviewer's point about the title.
3. Use the pooled-repository-bootstrap RD as the headline interval. It is essentially unchanged from before.
