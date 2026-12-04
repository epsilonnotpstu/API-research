# CONTAM plan: memorisation / contamination check for the open-weight replication (journal, Reviewer 2 M3)

Drafted by Claude (research assistant, task P02) on 2026-12-04, before any contamination run. To be hash-frozen by the supervisor together with `run_contam.py` and `score_contam.py` (e.g. `contam_plan_freeze.sha256`). The outputs and `contam_meta.csv` are frozen before `score_contam.py` runs once.

## Question
Reviewer 2 (M3) asks whether a coder could "recognise" the repair direction because it has seen the public repositories or fix commits. This plan tests two things with the open models of `OM_PLAN.md`:
1. whether these models carry item-specific outside knowledge of the repair;
2. whether the kind × direction association holds on items where such knowledge is impossible.

The open models are the testable case: their weights are pinned and their release dates are public. For the proprietary coders (GPT, Claude), see the interpretation section.

## Models and setting
- The same models, quantisation, Ollama long-context variants, temperature 0 and seed 20261203 as the OM run: O1 and O2 of the primary pair (`$L1`, `$L2` in the notebook).
- Coder labels `O1` and `O2`; outputs go to `outputs/contam_O1.csv` and `outputs/contam_O2.csv`.
- Each probe is a separate request with no shared conversation.
- No item files are sent. The model input is limited to:
  - the repository short name;
  - the operation;
  - the proposition the kind coders saw (from the package `items.csv`).
- `run_contam.py` keeps only `item_id, sample, repo` from `../analysis/items.csv`. The direction, fix SHA, dates and codes never reach a prompt, and a test enforces this.

## Probes (per item unless stated)
| Probe | Input | Asked | Purpose |
|---|---|---|---|
| `dir_bare` | repo + operation, nothing else | forced choice SPEC/IMPL, plus "do you specifically remember?" | direct memory of the direction (the probe Reviewer 2 and the task suggested) |
| `dir_anon` | proposition, repo withheld and the repo name masked in the text | forced choice + remembered | what can be **reasoned** from the proposition. This is a proposition-only baseline, not a contamination measure. |
| `dir_named` | repo + proposition | forced choice + remembered | as `dir_anon`, plus repository identity |
| `commit_named` | repo + proposition | fix-commit subject line + changed paths + remembered | recall of the fix (guided-instruction style, Golchin & Surdeanu 2024) |
| `commit_anon` | proposition, repo withheld | same | what a plausible subject looks like **without** repository knowledge |
| `fam` (per repo, 35 calls) | repo short name + one operation | GitHub `owner/name` | repository familiarity, which is direction-free |

**Why contrasts rather than raw accuracy.** The study's own claim is that the parent-state description (kind) predicts direction. Above-chance accuracy from the proposition alone is therefore expected even without memorisation; Reviewer 2's leakage point and the A3 control show the proposition carries this signal. So:
- `dir_bare` contains nothing to reason from;
- for the other probes, memorisation is measured as the **gain from adding the repository identity** (named minus anonymised), with the proposition held constant.

**Why no parent-file excerpts in `commit_*`.** Any content we give lets reasoning stand in for recall. The kind run already supplied the files. Here we isolate what the model brings from outside. This deviates from the "parent excerpt" in Reviewer 2's suggestion; the named/anonymised contrast plays the role of their reference condition.

## Metadata (supervisor, offline, after the runs; not model input)
Build `contam_meta.csv` with one row per distinct `fix_commit` in the 222 items. Columns:
- `fix_commit`;
- `owner_repo`;
- `commit_date` (ISO committer date);
- `subject` (first line of the commit message);
- `changed_files` (`|`-joined paths).

1. **owner/name per short repo name.**
   - 15 of the 35 repositories are mapped in `08_experiments/E7_mining/t50_repo_selection/selected.tsv` (`clone_name` → `repo`).
   - The other 20 come from the E10/E12/E13 mining manifests, or from the GitHub API search.
   - This is a factual lookup with no judgement.
2. **Per repository:**
   ```
   git clone --filter=blob:none --no-checkout https://github.com/<owner_repo>.git r
   ```
3. **Per fix commit:**
   ```
   git -C r show -s --format='%H%x09%cI%x09%s' <fix_commit>
   git -C r show --name-only --format= --no-renames <fix_commit>
   ```
   If a SHA is missing upstream (force-push), use the GitHub API `GET /repos/{owner}/{repo}/commits/{sha}`, which serves unreachable commits that GitHub still caches. Otherwise leave the row out; the item is then unscored for H-C3 and undated for S-post. Report the count.
4. Use the **committer** date: it approximates when the change became public. A squash-merge's committer date is the merge date.

## Release dates (upper bounds on training cutoff)
A model cannot have trained on a commit made after its weights were released. The cutoff used is the **latest release date among the models involved** (the contamination coders plus the OM kind pair), which is conservative. The supervisor verifies these dates before freezing:

| Ollama tag prefix | Release | Documented knowledge cutoff |
|---|---|---|
| `llama3.1` | 2024-07-23 | Dec 2023 |
| `llama3.3` | 2024-12-06 | Dec 2023 [1] |
| `qwen2.5` | 2024-09-19 | not published [2] |
| `gemma2` | 2024-06-27 | not published [3] |

- Any other model needs `--release TAG=YYYY-MM-DD` with a cited source, recorded in a deviation note.
- The documented cutoffs are not used for decisions, only reported.
- Using the release date is more conservative for Llama.

## Hypotheses and decision rules (α = 0.05, one-sided)
All are computed per coder (O1, O2) over the 222 items.

**Contamination detection (deliberately sensitive).** Each test is uncorrected. A signal from any test or any coder counts as a **contamination signal**, because a false alarm is the safe error here.
- **H-C1 (direction memory).**
  - Test: `dir_bare` accuracy above the majority-class rate p0 = 124/222 = 0.559. Exact binomial test, where a non-parsable answer counts as wrong.
  - Secondary: a within-repository label-permutation test (10,000 permutations). It separates item-level knowledge from a repository-level prior, such as "this project generates its spec from code".
- **H-C2 (repository identity adds direction information).**
  - Test: `dir_named` correct while `dir_anon` wrong, against the reverse. Exact one-sided McNemar test on the discordant pairs.
- **H-C3 (fix recall).**
  - Metric: token-F1 between the predicted and the real commit subject. Lower-case alphanumeric tokens, with a fixed short stop-word list.
  - Per item, the excess is F1(true subject) − mean F1(subjects of the other fix commits in the same repository). This cancels repository vocabulary and commit style.
  - Statistic: the difference-in-differences, named excess − anonymised excess. Mean over items whose repository has at least 2 distinct fix commits; one-sided sign-flip permutation test (10,000 flips, seed 20261204).
  - Signal if p < 0.05, **or** if named near-exact recall (F1 ≥ 0.8) reaches at least 5% of dated items.
  - Exact-match and near-exact counts are reported per repository, as Reviewer 2 asked.
  - The same difference-in-differences on changed paths is reported as secondary.

**H-C4 (robustness of the main result; primary contamination-free test).**
- Claim: P(SPEC | DELIBERATE) > P(SPEC | ACCIDENTAL) on **S-post**, the items whose fix was committed after the cutoff defined above.
- Kinds are the OM primary pair's final kinds (`codes_O1/O2.csv`: agreement, else UNCLEAR).
- Test: the same test as H-OM-1. One-sided Fisher exact p < 0.05, and the (sample, repo) cluster-bootstrap 95% CI of the risk difference excludes 0 (2,000 resamples, seed 1).
- INSUFFICIENT if either arm has fewer than 10 items.
- S-post is defined by the date alone, so it does not condition on the outcome.
- GPT final kinds on the same subsets are reported as secondary.

**Sensitivity subsets** (verdicts reported, not decisive):
- **S-unfamiliar:** neither coder names the repository's `owner/name`. Direction-free.
- **S-norecall:** neither coder says "remembered = yes" in any probe, and neither gives a near-exact subject. Direction-free, but self-report.
- **S-unguessed:** neither coder's `dir_bare` answer is correct. This is the task's suggested restriction. Because it selects on agreement with the outcome, it biases the direction base rates within each kind (it keeps items where direction ≠ guess). If the guesses are independent of kind, the sign of the association is preserved but its size is distorted. Read it only together with S-post.

**Descriptive:**
- parse failures;
- `dir_anon` accuracy (the proposition-only direction baseline, relevant to M6);
- `dir_bare` accuracy before vs after the cutoff (one-sided Fisher test; the Roberts et al. 2024 longitudinal design [5]);
- `fam` identification rate.

## Interpretation (fixed in advance)
| Contamination signal | H-C4 | Report |
|---|---|---|
| none | PASS | No evidence that these open models recall the repairs, and the kind effect holds on fixes made after their release. |
| yes | PASS | The open models carry some outside knowledge (name which probe). The kind effect nevertheless holds where recall is impossible, so memorisation does not explain it. |
| any | FAIL | The kind effect is not shown on post-release fixes. This is a limitation, reported as such. |
| any | INSUFFICIENT | Too few post-release items. Report the sensitivities and state that the date-based control was underpowered. |

**Limits.**
- A null contamination result for 8B–32B open models does **not** carry over to the proprietary coders, which are larger and were trained later. Their cutoffs are undocumented in our records (Reviewer 2 M3).
- The date split transfers to the proprietary coders only if their snapshot dates are recorded. In that case the supervisor may apply S-post with those dates as a descriptive analysis.
- Probes measure **elicitable** recall. A model may use knowledge it cannot verbalise; absence of a signal is not proof of absence [4].
- The repo-name mask is mechanical. Other identifiers in the proposition (package paths, product terms) can still reveal the project, which biases H-C2 towards no signal. S-post does not have this weakness.
- Quantisation and the Colab tier are recorded, as in OM.

## Effort
- About 1,145 short requests per model (222 × 5 + 35), each with fewer than 600 input tokens.
- Roughly 1–2 GPU-hours per model on T4/L4, much less than the kind run.

## References
1. Meta Llama 3.3 70B model card (knowledge cutoff December 2023; release 2024-12-06): https://build.nvidia.com/meta/llama-3_3-70b-instruct/modelcard
2. Qwen2.5 Technical Report (no cutoff date stated): https://arxiv.org/abs/2412.15115
3. Release dates and missing cutoffs for Gemma 2 and Qwen2.5 (secondary source; verify against the official cards): https://llm-stats.com/models/compare/gemma-2-27b-it-vs-qwen-2.5-32b-instruct
4. Golchin, S. & Surdeanu, M. Time Travel in LLMs: Tracing Data Contamination in Large Language Models. ICLR 2024 (guided instruction; exact or near-exact completion as the contamination signal): https://arxiv.org/abs/2308.08493
5. Roberts, M. et al. To the Cutoff... and Beyond? A Longitudinal Perspective on LLM Data Contamination. ICLR 2024 (training-cutoff natural experiment): https://arxiv.org/abs/2310.10628
