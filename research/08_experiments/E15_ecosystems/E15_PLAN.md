# E15: kind × direction in new ecosystems, TypeScript and Python (journal WP7): pre-registration

**Status: ready to freeze.**
- Drafted by Claude (claude-pstu P04) on 2026-12-05 and revised the same day after supervisor decisions (revision 1).
- Nothing has been run: no search, no clone, no mining.
- The supervisor freezes this plan, every script in this folder, the test file and `prior_repos.txt` (freeze point **F0**, `e15_plan_freeze.sha256`) **before any GitHub search**.
- Points that remain unverifiable before the run are marked ⚠️.

**Revision 1 (supervisor decisions, 2026-12-05).**
1. Channel P (paired commits) is dropped. E15 has one candidate rule: the T50 rule.
2. The target is 60 SPEC+IMPL items per ecosystem. The budget stays 1,500 final decisions per ecosystem.
3. Blind roles are fresh-context Claude Sonnet subagents launched by the supervisor. An optional second-family re-coding (K11/K12) is descriptive only.
4. The miner is a separate claude-pstu chat, **P07_e15_miner**.
5. BOTH items count toward the per-repository cap; the BOTH cap is 25 per ecosystem.
6. Fastify, Koa and Litestar are out of scope.
7. `prior_repos.txt` is supervisor-written.
8. Ignore rules are in `08_experiments/.gitignore`.
9. Clone location, N = 25, and `gh` pacing with a cache.

## 1. Why
- E13 showed that the kind → direction association generalises to 15 previously unused **Java/Kotlin/Go** repositories. E14 showed that it survives direction-blind, cue-free proposition writing.
- The reviewers' remaining generalisation objection is **ecosystem**. Every item so far comes from JVM or Go services, where the contract is a hand-written OpenAPI document or annotations (springdoc, swag) beside a checked-in document.
- E15 asks whether the association holds in the two most common non-JVM REST stacks:
  - **TypeScript:** NestJS; Express with swagger tooling;
  - **Python:** FastAPI; Flask with connexion, smorest or restx; Django REST framework with drf-spectacular or drf-yasg.
- E15 uses the E14 blind design from the start. The miner's proposition is used **only** as reference A for the matchers. No writer and no coder ever sees it.

## 2. Scope decision: code-first frameworks
In FastAPI, in NestJS with `@nestjs/swagger`, in tsoa and in drf-spectacular, the OpenAPI document is **generated from code**. Three cases follow.

| Case | Example | Can a SPEC-direction fix exist? | In E15? |
|---|---|---|---|
| (a) Document-first: a checked-in document is consumed by code at runtime or by a code generator | connexion `add_api('openapi.yaml')`; `express-openapi-validator`; stubs generated from a spec | Yes, as in JVM/Go | **In** (contract mode **D**) |
| (b) Code-first **with** a checked-in document (generated snapshot or hand-maintained copy) **and** a documentation layer in code | NestJS `@ApiProperty`/`@ApiResponse`; FastAPI `responses=`, or `status_code=` overridden by an explicit `JSONResponse`; drf `@extend_schema`; swagger-jsdoc `@openapi` blocks | Yes, but only through **documentation-only constructs** (constructs that change the generated document but not the observable response). Divergences in dual-role constructs (Pydantic field types under `response_model`; a NestJS DTO field with both `@ApiProperty` and class-validator) are impossible by construction | **In** (contract mode **A**) |
| (c) Code-first **without** any checked-in document | most FastAPI services | Largely impossible by construction for schema facets; no frozen contract artefact exists to put in `contract/` | **Out** |

**Justification.**
- (c) is excluded by the T50 selection criterion 1 that E15 keeps unchanged: a checked-in, content-verified OpenAPI document at HEAD. A SPEC fix there would mean editing a construct that is often also the behaviour. The package layout (`contract/` vs `impl/`) would also have to change. Including (c) would make the SPEC base rate depend on framework mechanics rather than on developer choice.
- (b) is kept. It is the direct analogue of the springdoc and swag repositories already in E10–E13. The T50 rule for Go annotations ("annotation sources qualify only alongside a checked-in document") is applied to every E15 annotation role (`mine_e15.py: roles_for`).
- **Contract mode** (D or A) is recorded per item, mechanically (`mine_e15.contract_mode_at`): **D** if a production source file at the parent names a root document's file name in a string literal, otherwise **A**. ⚠️ This heuristic is unvalidated on real repositories. A document loaded through a computed path would be misclassified as A. Mode-stratified results are therefore secondary (§8).
- **The selection funnel reports** how many searched repositories fell under (c), as criterion C1 failures. This is a stated limitation of the generalisation claim.
- **Server frameworks outside the two named stacks** (Fastify, Koa, Litestar and others) are out of scope. They fail C7.

## 3. Repository selection (`select_repos.py`; all steps mechanical)
The selection is adapted from `E7_mining/t50_repo_selection`. It changes T50 in three ways, each removing a manual or unverified step:
1. a fixed token rule replaces T50's manual reading of names and topics;
2. OpenAPI files are content-verified (T50's `check.sh` counted file names);
3. a seeded draw replaces "take all".

**Network access** goes only through the miner's authenticated `gh api` CLI, wrapped by `Gh`:
- every raw response is cached under `selection/raw/gh/` (git-ignored, because it holds upstream file bytes), with an `index.jsonl` of the calls;
- search calls are paced at 2.2 s or more (below 30/min) and core calls at 0.8 s or more (below 4,500/h);
- failures (403/429 rate limit, 5xx, network) back off for 15, 60, 120, 300 and 600 s, then retry;
- a 404 is cached and treated as "absent";
- an interrupted step is resumed by rerunning it, and cached calls are replayed.

**Step 1. Search** (`search`; network). For each ecosystem, one query per topic:
`topic:<t> language:<L> stars:>=50 pushed:>=2026-01-01 created:<2025-01-01 archived:false fork:false`, up to 10 pages of 100, sort=updated.

| Ecosystem | Language | Topics |
|---|---|---|
| ts | TypeScript | nestjs, express, openapi, openapi3, swagger, rest-api |
| py | Python | fastapi, connexion, django-rest-framework, drf, flask, openapi, openapi3, swagger, rest-api |

The deduplicated results go to `selection/raw/search_<eco>.jsonl`. ⚠️ GitHub search results are time-dependent and capped at 1,000 per query, so the frozen raw file, not the query, defines the sampling frame.

**Step 2. Screen** (`screen`; offline). Exclude a repository if any of the following holds:
- **Prior study:** its `owner/name` appears in the supervisor's `prior_repos.txt` (`clone_name<TAB>owner/name`; a line without `owner/name` excludes by bare name);
- **Name/topic token:** a token of its name or of any topic is in the fixed list (awesome, boilerplate, starter, template, example, demo, tutorial, course, sdk, client, lib, library, plugin, cli, generator, codegen, framework, toolkit, realworld, …; `EXCLUDE_TOKENS`);
- **Language:** the GitHub language is not the ecosystem language;
- **Archived or fork;**
- **Size:** larger than 1 GB;
- **Stars:** fewer than 50;
- **Licence:** the SPDX id is neither OSI-approved nor NOASSERTION/OTHER.

**Step 3. Check** (`check`; network; metadata, HEAD tree and HEAD manifest/contract files only; no commit content). Every remaining repository must meet all of:

| # | Criterion | Compared with T50 |
|---|---|---|
| C1 | ≥ 1 OpenAPI/Swagger file at HEAD outside test, example, mock and vendor paths (the `check.sh` name rule plus the mining exclusion rule), **content-verified** as a 2.0 or 3.x root (first 5 by depth) | stricter |
| C2 | GitHub primary language is TypeScript (ts) or Python (py) | ecosystem |
| C3 | ≥ 300 commits on the default branch | same |
| C4 | ≤ 1 GB | same |
| C5 | not archived, not a fork | same |
| C6 | OSI licence at HEAD: SPDX allow-list, else the LICENSE text classified by T50's `licence_class`; no detectable licence counts as UNKNOWN and fails | same rule, mechanised |
| C7 | a supported server framework in a HEAD manifest (≤ 10 manifests, depth ≤ 3). **ts:** `@nestjs/core`, or `express` in `dependencies`. **py:** connexion > fastapi > djangorestframework > flask with one of flask-smorest, flask-restx, flasgger or apispec | new |

- A call that still fails after the backoff schedule marks the repository ERROR. One further pass is made. A persistent ERROR excludes the repository, and the exclusion is reported.

**Step 4. Select** (`select`; offline). Qualifying repositories are ordered by HMAC-SHA256(seed, lower-case full name). The first **N = 25** per ecosystem are taken. Every other repository is listed with its reasons in `excluded_<eco>.tsv`.
- **Seed** = SHA-256 of the frozen `e15_plan_freeze.sha256`, written to `seed_e15.txt`. The seed is therefore fixed by F0, before any search.

**Clones.** Bare clones go to `/run/media/afridi/Shared Data/api_research_upstream_e15/<owner>__<name>.git` (NTFS; the path contains a space, so always quote it). Bare clones materialise no upstream file names, so NTFS naming limits do not apply. Heads are recorded in `selection/heads.tsv`, and the clones are never fetched again.

## 4. Candidate detection (`mine_e15.py`; frozen pool, no review before F2)
A non-merge commit is a candidate if its subject matches the correction cue (`CUE`, verbatim from `mine.py`), does not match `SKIP_MESSAGE` (verbatim), and it touches at least one of:
- **openapi_root:** a content-verified OpenAPI root;
- **openapi_ref:** a data file reachable by local `$ref` from a known root, at the parent or at the fix (exact closure, `mine2.reachable` ported);
- **contract_annotations:** a production source carrying a code-level contract layer, counted only when a root document exists at the parent or the fix:
  - **ts:** `@nestjs/swagger` import plus `@Api*(`; `tsoa` import plus `@Route/@Response/…`; JSDoc `@openapi`/`@swagger`;
  - **py:** FastAPI import plus a route decorator with `responses=`, `response_model=`, `status_code=`, `summary=`, `response_description=`, `openapi_extra=` or `deprecated=`; drf-spectacular/drf-yasg import plus `extend_schema`/`swagger_auto_schema`; flask-smorest/restx/flasgger/apispec import plus `@x.doc/response/arguments/expect` or `swag_from`;
- **production_behaviour:** a production source on a behaviour path. This is the mine2 `BEHAVIOUR` pattern, verbatim, plus ecosystem tokens: controller, router, guard, pipe, dto, service, views, serializers, schemas, dependencies, ….

**Path rules.** The `EXCLUDE` pattern applies verbatim, plus `__tests__`, `e2e`, `dist`, `build`, `migrations`, front-end folders, `*.d.ts`, `test_*.py` and `conftest.py`.

**Ranking.** Descending score (10 × cue strength + operation-path bit, as `mine3`), then SHA, per ecosystem. Per-repository rank follows. Candidate IDs are `E15TS000001…` and `E15PY000001…`.

**Fix to the T50 code.** The `$ref` role is recorded once, not once per revision (mine3 duplicated it). This does not change any inclusion.

**No-cue audit sample (descriptive; answers WP5's "random, cue-free sample" question).**
- Per ecosystem, exactly 60 cue-free, non-skip commits that touch a data or production path.
- They are taken round-robin over the selected repositories, in seeded HMAC order within each repository.
- Each is screened once with the same codes plus MISMATCH_RESOLVING_SPEC/IMPL/BOTH. No item is built.
- This estimates how many mismatch-repairing commits the cue filter misses.

## 5. Review rubric (`review_e15.py`; miner chat P07 only)
**Who reviews.**
- All review is done by one claude-pstu chat, **P07_e15_miner**. It never fills a blind role.
- Blind roles are filled only by supervisor-launched subagents that have not seen any key, any miner output or the P07 transcript (§7).

**Procedure: unchanged from T50.**
- Candidates are reviewed one at a time, in the round-robin order of the selection: rank 1 of every repository, then rank 2, and so on, separately per ecosystem.
- A preview ledger forbids opening a second candidate before the current one is final.
- Each decision records its code, a reason of at most 25 words, the sanitised patch and its hash.
- A licence gate is applied at the parent commit.
- Caps: 2 items per fix and 10 per repository. **BOTH items count toward the repository cap.** Over-cap operations are dropped in byte order of the operation string (direction is never read) and recorded as FIX_CAP or REPO_CAP.
- Every accept specification is archived in `key/e15_accept_specs/`.

**Accept** requires an operation-level discrepancy established **from the parent state alone**, with parent locators on both sides, and a resolving patch. Truth direction:
- **SPEC:** only contract-layer constructs change for that discrepancy;
- **IMPL:** only behaviour changes;
- **BOTH:** both change.

**Contract layer, per framework.**
- The checked-in document, plus documentation-only constructs: `@Api*` decorators, swagger-jsdoc blocks, `responses=`/`summary=`/`description=`, examples and `Field(description=…)`, `@extend_schema`.
- A dual-role construct counts as behaviour. Examples: a Pydantic or class-validator type or constraint that validates; a decorator `status_code=` that is not overridden.
- The miner must argue statically, with locators, that a changed construct is documentation-only at the parent. ⚠️ This is a judgement step with no runtime check, as in all earlier rounds.

| Code | Meaning | Status |
|---|---|---|
| ACCEPT | Parent mismatch established; the fix is SPEC or IMPL (at least one kept item is SPEC/IMPL) | accepted |
| **BOTH_CHANGED_PARENT_MISMATCH** (new) | Parent mismatch established, but the fix changes both surfaces for it. A BOTH item is built and goes through the full blind pipeline. Up to **25** BOTH items are packaged per ecosystem; beyond that the decision is still recorded and the items are logged as BOTH_CAP | accepted_both |
| BOTH_CHANGED_TO_NEW_BEHAVIOUR | **Narrowed:** both surfaces move to a new behaviour, and **no** parent mismatch is established (a feature change) | rejected |
| NO_PARENT_MISMATCH, TOO_LARGE_TO_ESTABLISH | as before | deferred |
| NOT_CONTRACT_RELATED, NEW_FEATURE_OR_ENDPOINT, REFACTOR_OR_RENAME, GENERATED_OR_DOCS_ONLY_CHURN, TEST_OR_CLIENT_ONLY, OTHER (incl. LICENCE) | as before | rejected |

**Why BOTH is recorded.**
- In R1, BOTH_CHANGED rejections outnumbered accepted candidates: 184 vs 134 (`selection_output.txt`).
- The old code mixed two situations: "a parent mismatch fixed on both sides" and "a feature change".
- E15 separates them and codes BOTH items blind, so the paper can report P(kind | BOTH) beside P(kind | SPEC) and P(kind | IMPL). BOTH items never count toward the target and are excluded from H-E15-1, as in E13.

**Miner records per item.** These are inherited from T50, with E15 additions:
- the reference proposition `"<METHOD> <path>: contract says X; implementation does Y"`;
- the miner's confidence (1–3);
- contract kind, mismatch family, ecosystem, framework, contract mode and licence at parent.
- **The miner's proposition goes only to the matchers.**

## 6. Item package (`build_e15.py --stage items`)
- **Layout:** identical to `e7/e10/e12/e13_blind`: `<ID>/contract/<repo path>`, `<ID>/impl/<repo path>` (≤ 8 implementation files), `items.csv`, `README.md`.
- **Pipeline:** `E7_mining/build.py:prepare()` is reused unchanged at run time. It covers:
  - parent provenance, privacy and attribution redaction (preserving line counts);
  - projection of large specs onto the operation and its `$ref` closure, with the `build_t50` mounted-prefix adapter;
  - cross-item exclusion;
  - the child-content and message-leak checks.
- **E15 adapters, each unit-tested:**
  - redaction markers in `.ts`/`.js` files are written as `//` comments;
  - helper files are taken from TS relative imports and Python imports, restricted to DTO, schema, model, validator, constant and dependency names (build.py's helper rule is JVM-only);
  - IDs are `G001…` in HMAC(salt) order, with a fresh salt;
  - **`items.csv` = item_id, repo, operation: no proposition column**;
  - the forbidden-word list is extended with E14, E15 and WP7.

## 7. Blind pipeline (E14 design, applied to all E15 items, including BOTH)
| Step | Role | Package | Task file |
|---|---|---|---|
| 1 | Writer **W4** | `e15_write_b1…bN` (14 items each; item_id, repo, operation + files) | `TASK_WRITE_E14.md`, verbatim (hash-checked) |
| 2 | Matchers **J5, J6**, independent | `e15_match/pairs.csv` (A = miner, B = W4) | E14 `TASK_MATCH.md`, verbatim |
| 3 | Coders **K9, K10**, independent | `e15_code_b1…bN` (W4's propositions; NONE dropped) | E14 `TASK_CODE.md`, verbatim |
| 4 (optional) | Second-family re-coders **K11, K12** (Codex after 2026-12-29, or an open-weight model) | `e15_recode_b1…bN`: fresh copies of the step-3 packages, without any K9/K10 output | E14 `TASK_CODE.md`, verbatim |

- **Who fills the roles:** steps 1–3 use **fresh-context Claude Sonnet subagents launched by the supervisor**, one per package directory, confined to it, as in E14.
  - They have never seen any `key/` file, any P07 output or transcript, or another role's output.
  - The supervisor has seen the keys, so it makes no item-level judgement.
  - All three confirmatory roles come from one model family. This is a documented limitation.
- **Step 4** is descriptive only. It runs after F6, never changes a verdict, and is reported whether or not it agrees.
- **Final codes:** match primary = J5. Kind: K9 = K10 gives the code; otherwise UNCLEAR (excluded from 2 × 2 tables, reported).

## 8. Hypotheses (α = 0.05; scorer `score_e15.py`, which calls E14's frozen functions)
- **H-E15-1 (primary).**
  - Population: truth SPEC or IMPL; W4 ≠ NONE; J5 = SAME. Both ecosystems pooled.
  - Claim: P(SPEC | DELIBERATE) > P(SPEC | ACCIDENTAL).
  - **PASS** requires all of:
    - a one-sided Fisher exact test p < 0.05;
    - a repository-cluster bootstrap 95% CI of the risk difference that excludes 0 (2,000 resamples, seed 1; clusters = ecosystem:repository);
    - both arms with at least 8 items. Otherwise the verdict is **INSUFFICIENT**.
- **H-E15-2 (wording compliance).** At most 10% of W4's non-NONE propositions match E14's cue regex. If this fails, sensitivity (c) carries the weight.
- **Sensitivities.** Each uses the same rule:
  - (a) J5 ∈ {SAME, PARTIAL};
  - (b) J5 = J6 = SAME;
  - (c) cue-free propositions only.
- **Secondary verdicts.** Same rule, reported, not confirmatory:
  - per ecosystem (ts, py);
  - per contract mode (D, A).
- **Descriptive:**
  - the funnel per ecosystem, with every reason code (including both BOTH codes, LICENCE and the caps) and frameworks;
  - per-repository yield;
  - J5–J6 κ and K9–K10 κ;
  - final kinds;
  - SAME rate by truth direction (a selection check);
  - P(kind | BOTH);
  - the negative control J5 = DIFFERENT;
  - the largest leave-one-repository-out p;
  - the no-cue audit, by ecosystem;
  - the E15 risk difference beside the E14 pooled risk difference (0.77 − 0.12), with no test;
  - if step 4 ran: K11–K12 κ, agreement with the K9/K10 final kinds, and the H-E15-1 table with re-coded kinds (no verdict).

## 9. Stopping rule and budget
- **Separate per ecosystem.**
  - **Target:** stop as soon as **60 SPEC + IMPL items** are accepted. BOTH items never count.
  - **Budget:** after **1,500 final decisions**, stop at the end of the round in progress. `review_e15.py next` reports `budget`, and the miner records `stop`.
  - **Exhaustion:** stop when the pool is exhausted or every repository is capped.
  - An ecosystem that stops short does not pass its quota to the other.
- **No-cue audit:** 60 commits per ecosystem, screened once, after both ecosystems have stopped.
- **Expected effort** (⚠️ from T50's yield: 61 items / 947 reviews; the TS/Py yield is unknown): about 950 reviews per ecosystem. The worst case is 3,000 decisions plus 120 audit screens.
- **If fewer items result:** E15 runs on what exists. Each test whose minimum is unmet is INSUFFICIENT, and no further look is taken.
- **Blind roles** run once each. Usage-limit interruptions are resumed in the same session.

## 10. Power note (exact Fisher enumeration plus a cluster simulation; `power_e15.py`)
Base rates come from E14 (J3 = SAME items):
- P(SPEC | DELIBERATE) = 0.77 and P(SPEC | ACCIDENTAL) = 0.12;
- ACCIDENTAL share of coded items = 0.27;
- SAME rate = 0.55; NONE rate = 0.04.

| SPEC+IMPL items | SAME | ACC share | analysable (DEL/ACC) | Fisher power at E14 effect | MDE risk difference (80%, p_ACC = .12) | power at .60 vs .25 |
|---|---|---|---|---|---|---|
| **120 (target)** | .55 | .27 | 63 (46/17) | 1.00 | 0.36 | 0.73 |
| 120 | .55 | .15 | 63 (54/9) | 0.98 | 0.47 | 0.50 |
| 120 | .40 | .27 | 46 (34/12) | 0.99 | 0.43 | 0.58 |
| 100 | .55 | .27 | 53 (39/14) | 1.00 | 0.39 | 0.65 |
| 80 | .55 | .27 | 42 (31/11) | 0.99 | 0.46 | 0.52 |

- **Cluster simulation** (63 items over 28 repositories, repository random effect SD 0.8 on the logit scale, full PASS rule including the bootstrap): PASS 0.99 at the E14 effect, 0.75 at 0.65 vs 0.25, 0.51 at 0.60 vs 0.30. With 46 items over 22 repositories, PASS is 0.93 at the E14 effect.
- **The binding risk is the ACCIDENTAL arm.** At 63 analysable items, P(ACC arm < 8) is 0.002 at a share of 0.27, 0.05 at 0.20 and 0.25 at 0.15. At 100 items it was 0.01, 0.14 and 0.45.
- **Conclusion.** The 120-item target detects an E14-sized effect almost surely, and risk differences of about 0.36 or more with 80% power. Per-ecosystem tests (about 31 analysable items each) will often be INSUFFICIENT and are secondary.

## 11. Data handling and ignore rules
| Output (written by) | Contains | Git |
|---|---|---|
| `E15_ecosystems/key/**` (mine, review, build) | pool sources, evidence diffs, previews, decisions, items, accept specs, licences, key, salt, build log, no-cue sample and decisions | ignored: `E15_ecosystems/key/` |
| `E15_ecosystems/selection/raw/**` (select_repos) | search results and the `gh` response cache (includes upstream spec and manifest bytes) | ignored: `E15_ecosystems/selection/raw*` |
| `E2_labelling/e15_*/G###/` (build) | parent-state source excerpts | ignored: `E2_labelling/e15_*/G*/` |
| `selection/{seed,screened_out,meta,selected,excluded}_*.tsv`, `selection/heads.tsv` | repository metadata only | tracked |
| `pool_e15.json`, `pool_e15_inventory.json`, `freeze_e15.json`, `summary_e15.json`, `yield_e15.csv`, `e15_*freeze.sha256`, `seed_e15.txt` | IDs, paths, counts, hashes | tracked (see extra pattern 1) |
| `e15_blind/{items.csv,README.md}`, `e15_write_b*/{items.csv,TASK_WRITE.md,props_W4.csv}`, `e15_match/*`, `e15_code_b*/…`, `e15_recode_b*/…` | operations, propositions, codes | tracked after F6 |

**Extra patterns the supervisor may want** (not covered by the three rules above):
1. `E15_ecosystems/pool_e15.json`: not private, but possibly large (T50's `pool3.json` is ignored for size). Its hash is in `freeze_e15.json`.
2. **P07 miner transcripts**, e.g. `09_collab/claude_pstu/logs/P07_*`: they contain upstream patch excerpts and the truth decisions. This path is outside `08_experiments/.gitignore` and needs a rule at the repository root or in `09_collab/`. They must never be shown to a blind role.

Because `E15_ecosystems/key/` is ignored as a whole, `e15_key.csv` and the decisions reach reviewers only through the freeze hashes and the replication archive, as with the licence-gated E14 excerpts.

## 12. Freeze points
| Point | What is frozen | Hash file |
|---|---|---|
| F0 | plan, scripts, tests, `prior_repos.txt`; `seed_e15.txt` is then derived from it | `e15_plan_freeze.sha256` |
| F1 | selection outputs and clone heads | `e15_selection_freeze.sha256` |
| F2 | pool and no-cue sample | `freeze_e15.json`, written by `mine_e15.py pool`, plus `e15_pool_freeze.sha256` |
| F3 | review complete | `e15_review_freeze.sha256` |
| F4 | `e15_blind` package | `e15_packages_freeze.sha256` |
| F5 | writer outputs | `e15_writer_freeze.sha256` |
| F6 | matcher and coder outputs | `e15_outputs_freeze.sha256` |

- **Scoring:** once, after F6.
- **Deviations:** any change after F0 is limited to mechanical fixes that change no logic. It is disclosed in `E15_DEVIATIONS.md` before scores are reported.

## 13. Threats
- **Search frame:** GitHub topic search over-represents repositories that self-label. The frame is frozen and reported, but it is not a random sample of TS/Py services.
- **Code-first scope:** code-first services without a checked-in document (case c) are out of scope, so the claim covers only services with a contract artefact.
- **Documentation-only judgement:** in mode A, SPEC fixes are restricted to documentation-only constructs, so the SPEC base rate may be lower there. This is reported per mode.
- **One model family** fills all confirmatory blind roles. The optional K11/K12 re-coding is descriptive only.
- **Static judgement:** truth direction and "documentation-only" are judged statically, with no runtime replay (WP6 addresses runtime).
- **One miner chat:** one reviewer makes every acceptance and direction decision, as in earlier rounds.
- **⚠️ Unverified mechanics:**
  - GitHub API field names and the `gh` error texts used for 404 detection are taken from the documentation as I remember it, not tested against the live API;
  - the framework and annotation regexes, and the D/A rule, were tested only on synthetic fixtures (`test_e15.py`).
