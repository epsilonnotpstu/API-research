# Spec or Bug? What Predicts Which Side Developers Repair When a REST API and Its Contract Disagree

[[AUTHORS]]

*Manuscript prepared for Empirical Software Engineering (Springer). Markdown source; to be converted to svjour3. Placeholders of the form `[[PENDING-…]]` mark results of pre-registered studies that are still running; they will be filled from the frozen scorers' outputs and must not be read as results.*

---

## Abstract

**Context.** When a REST implementation and its OpenAPI contract disagree, a failing schema-based test does not say which artifact is wrong.

**Objective.** We ask which side developers repair, and whether an observable property of the divergence, its *kind*, explains that choice before the fix is known.

**Method.** We mined 223 divergence items from 149 real contract-alignment fixes in 36 public Java, Kotlin and Go services, in five disjoint samples mined after the hypothesis was frozen; the last came from repositories never used before. Blind LLM coders saw only the parent state and classified each divergence as *deliberate* (behaviour produced by code written for it) or *accidental* (a side effect of an omission). Plans and scorers were hash-frozen before use. Robustness studies re-described every item without knowledge of the direction (the last three samples also without causal vocabulary), re-coded items with a second model family, and examined selection, clustering and a trivial baseline.

**Results.** Across the five samples, 118 of 145 deliberate divergences were repaired in the contract, against 6 of 74 accidental ones (random-effects odds ratio 40.3, 95% CI [14.9, 109.4], I² = 0%; repository-cluster bootstrap risk difference 0.73 [0.62, 0.83]). It held with direction-blind, cue-free propositions (37/48 vs 3/26 in the last three samples), with a second model family, and without server-error vocabulary, where a trivial error-mention rule failed. As a triage rule, kind did not beat a forced-choice LLM. Human validation is pending ([[PENDING-HV: human–human κ; association with human kinds]]).

**Conclusion.** In every check completed so far, divergence kind is a robust, interpretable explanation of repair direction: accidental divergences are almost always repaired in the code, while deliberate ones usually, but not always, lead to a contract change. Tools should not assume that the implementation is wrong; kind should explain and check a triage decision, not replace it.

**Keywords:** REST APIs · OpenAPI · specification–implementation inconsistency · test oracle · repair direction · LLM-based annotation · pre-registration

---

## 1 Introduction

Schema-based REST testing tools use the OpenAPI document twice: to generate requests and to judge responses. EvoMaster [Arcuri2019], Schemathesis [HatfieldDodds2022], RESTler [P006], RESTest [MartinLopez2021] and RestTestGen [Corradini2022] all report a failure when the observed behaviour of the service violates its contract. Such reports are common. In fifteen days of online testing of 13 industrial APIs, 63% of failures and 50% of faults were disconformities between specification and response [P001], and nearly all of more than 1,000 public specifications showed mismatches [P004]. Each of these reports has at least two possible origins: the implementation is faulty, or the specification is wrong, incomplete or stale. The tools we reviewed report the violation; none of them says which side to repair. The authors of RESTest list automated classification of failures into faults as an open opportunity (replication package of [P001]).

This question is a concrete instance of the test oracle problem [Barr2015]. A contract is an oracle that can itself be wrong, and the decision about which artifact to change falls to the developer. The decision matters in practice. If a tool, or an LLM-based repair agent, assumes that the implementation is wrong, it will propose code changes that break clients who depend on deliberate behaviour. If it assumes that the contract is wrong, it may legitimise a bug by documenting it.

We call the question *repair-direction triage*: given a divergence between a contract and an implementation, which artifact will the developer change? We study it empirically on real fixes, and we ask whether a property of the divergence that can be judged *before* the fix, from the parent state alone, explains the answer. The property is the divergence *kind*. A divergence is **deliberate** if the implementation behaviour comes from code explicitly written to produce it, such as a guard, an explicit status code or a declared route. It is **accidental** if the behaviour is a side effect of an omission, such as an unhandled exception or a missing branch.

### 1.1 Why this needs a careful design

The obvious way to study this question is also the most fragile. Repair directions come from version history, divergences must be described in words, and kinds must be judged by someone. In our study all three steps were carried out by large language models (LLMs) acting as blind, role-separated instruments. That raises three risks that two independent reviews of an earlier version of this work rightly emphasised. First, the person or model who describes the divergence may know the fix and phrase the description in a way that leaks the direction. Second, "deliberate" may be little more than a restatement of "the developer intended it, so they kept it". Third, LLM coders may agree with one another for reasons unrelated to the construct. We therefore organise the study in three phases (exploratory, confirmatory, robustness and generalisation) and pre-register every confirmatory test, including a new leakage control that re-describes every later item without knowledge of the repair direction and without causal vocabulary.

### 1.2 Research questions

- **RQ1 (Visibility; exploratory).** How visible are contract and code faults to schema-based fuzzers, and is single-sided blame (spec *or* code) adequate for the divergences they expose?
- **RQ2 (Kind and direction; confirmatory).** Does the kind of a divergence, judged blind from the parent state, predict which side the developer repairs? How large is the association across independent samples, once clustering by repository and fix is taken into account?
- **RQ3 (Robustness).** Is the association an artefact of the measurement?
  - **RQ3a (Leakage).** Does it survive descriptions written by a reader who does not know the direction and may not use causal or omission vocabulary?
  - **RQ3b (Instrument).** Does it depend on the coders' model family, and how does LLM coding compare with human coding?
  - **RQ3c (Trivial cues and selection).** Is it explained by mechanically observable error vocabulary, by the miner's confidence, by the contract style, or by the exclusion of commits that changed both sides?
  - **RQ3d (Generalisation).** Does it hold on repositories selected mechanically and never used before?
- **RQ4 (Triage).** How accurately do a zero-shot LLM, an intent-evidence codebook, the kind rule, and combinations of them predict the repaired side, and how stable is that accuracy across samples?

RQ2 and RQ3 carry the main claim. RQ1 motivates the problem. RQ4 tests the obvious practical use of the finding and reports a mostly negative result.

### 1.3 Contributions

1. **A labelled corpus of repair directions.** 248 divergence items from 174 real contract-alignment fixes in 40 repositories, each with the developer's repair direction and a licence-checked excerpt package of the parent state. The 223 confirmatory items form five disjoint samples.
2. **A blind coding instrument for divergence kind**, with intra-model consistency, inter-model agreement and (pending) human reliability reported separately.
3. **Confirmatory and robustness evidence for the kind → direction association.** It replicates in five disjoint samples with no detectable heterogeneity, at the level of fix clusters where this was tested (S3–S5 and the cross-family re-coding of S1–S3), with two model families, on repositories never used before, with direction-blind descriptions in two pooled tests that together cover every sample (cue-free for S3–S5), and within items that carry no server-error vocabulary.
4. **A negative triage result.** On real fixes, the accuracy of LLM triage varies strongly between samples, and neither a kind-based rule nor any pre-registered combination with it beats a forced-choice LLM.
5. **A pre-registered, hash-frozen protocol for LLM-coded empirical studies**, with every amendment and deviation disclosed with its timing, a reason-coded selection funnel for every mining round that logged reason codes (all except the first round of S1), and a replication archive whose frozen scorers reproduce their outputs byte for byte.

### 1.4 What is new in this journal version

This article extends a conference-style manuscript in seven ways: (i) a random-effects meta-analysis and a repository-cluster bootstrap replace pooled item-level tests as the primary summary; (ii) a new pre-registered study re-describes all items of the three later samples with direction-blind, cue-free propositions (the earlier study covered only the first two samples); (iii) a trivial error-mention baseline and a vocabulary-stratified analysis test the obviousness and leakage concerns; (iv) a selection analysis reports the reason-coded mining funnel, including candidates rejected because both sides changed to a new behaviour; (v) a pre-registered human validation and (vi) a pre-registered open-weight model replication are in progress and are reported with placeholders; and (vii) the study is reorganised into phases, with the experiment inventory moved to Appendix A.

### 1.5 Structure

Section 2 introduces the background and a running example. Section 3 reviews related work. Section 4 describes the three-phase design, the mining, the instrument and the analyses. Sections 5–8 answer RQ1–RQ4. Section 9 discusses implications and the cases where the kind rule fails. Section 10 discusses threats to validity and Section 11 concludes.

---

## 2 Background and Running Example

### 2.1 Contracts, implementations and their divergences

An OpenAPI document describes, for each operation (an HTTP method and a path), the accepted parameters and request bodies, the possible status codes, and the response schemas. In *design-first* projects the document is a checked-in YAML or JSON file that developers edit by hand. In *code-first* projects it is generated from annotations in the code, for example springdoc, Swagger or JAX-RS annotations in Java. Our corpus contains both styles (Section 4.2); we call the document or the annotations the *contract surface* and the code that produces the behaviour the *behaviour surface*.

A **divergence** is a specific, pre-existing disagreement between what the contract says about an operation and what the implementation does. We describe each divergence by a one-line **proposition** in a fixed neutral template: `<METHOD> <path>: contract says <X>; implementation does <Y>`. A **contract-alignment fix** is a commit that resolves such a divergence. Its **repair direction** is SPEC if only the contract surface changed, IMPL if only the behaviour surface changed, and BOTH if both changed. Repair direction is the developer's decision. It is not an objective fault location: a SPEC repair can legitimise behaviour that a reviewer would call a bug.

### 2.2 Divergence kind

The coders judge whether the behaviour *Y* comes from project code explicitly written to produce it.

- **DELIBERATE:** *Y* comes from explicit code written for it: a guard, validation or required flag; an explicit status code or response; a serialization, naming or type choice; an explicit branch; a declared route.
- **ACCIDENTAL:** *Y* is a side effect of an omission or oversight: an unhandled exception or null dereference; a missing branch; an unset header or content type; an unhandled framework default; an ordering error; a reused variable or cache.
- **UNCLEAR:** the artifacts do not settle it.

Every code must cite a parent-state `file:line` locator and give a rationale of at most 40 words. A secondary field, **contract specificity**, records whether the contract makes an explicit, dedicated statement about the behaviour (SPECIFIC) or whether its position comes from boilerplate, a default, a shared schema or silence (GENERIC).

Kind is judged from the parent state, before the fix. Whether the developer later keeps *Y* is not visible to the coder. This distinguishes the construct from "the developer intended *Y*", which is only known after the fact. We return to this distinction in Section 9.4.

### 2.3 Running example

Two items from the first confirmatory sample illustrate the setting. Both propositions were written by the miner in the neutral template; identifiers are shortened.

- **A deliberate divergence repaired in the contract.** In a water-management data service (`cwms-data-api`), the proposition reads: *GET …/profile-instance/…: contract says `start` and `end` are optional with default years 1800 and 3000; implementation does require both query parameters before retrieving the profile instance.* The requirement comes from an explicit check in the handler, so both blind coders coded it DELIBERATE. The developer made both parameters required in the contract (SPEC).
- **An accidental divergence repaired in the code.** In an asset-administration-shell server (`basyx-java-server-sdk`), the proposition reads: *GET /lookup/shells: contract says `assetIds` is optional; implementation does call stream on the nullable `assetIds` argument.* A request without the parameter fails with an exception that no code was written to produce. Both coders coded it ACCIDENTAL. The developer added the missing null handling (IMPL).

A schema-based fuzzer would flag both operations, in the first case as a valid request rejected and in the second as a server error. Without further information both reports look like implementation bugs. Only the first was resolved by changing the contract.

---

## 3 Related Work

### 3.1 The contract as test oracle in REST API testing

Black-box and white-box REST fuzzers use the OpenAPI document as both input model and oracle. RESTler infers producer–consumer dependencies and fuzzes stateful sequences [P006]. EvoMaster generates system tests with evolutionary search, in white-box and black-box modes [Arcuri2019]. Schemathesis derives property-based tests from the schema and checks responses against it [HatfieldDodds2022]. RESTest supports constraint-aware black-box testing, including inter-parameter dependencies [MartinLopez2021]. RestTestGen tests nominal and error scenarios [Corradini2022]. Surveys and tool comparisons describe this landscape and its open problems [P002, P003, P004]; LLM-assisted approaches now enrich specifications with constraints and examples drawn from their natural-language descriptions [Kim2024].

The usual oracles are 5xx responses and schema violations. Both are implicit oracles in the sense of Barr et al. [Barr2015]: they need no expected output, but they presuppose that the contract is right. Several studies show that the presupposition often fails. Martin-Lopez et al. found that disconformities between specification and response dominated the failures of online testing [P001]; Kim et al. found mismatches in nearly all of more than 1,000 public specifications [P004]; Zhang and Arcuri name faulty or under-specified schemas as a main obstacle to fuzzer coverage [P003]; and recent work on access-policy oracles notes that many findings are of doubtful severity [P015]. Mazhar et al. inject faults into OpenAPI documents to measure their effect on black-box testing effectiveness, holding the implementation fixed [arXiv2607_12101]. None of these studies attributes a reported failure to one side or predicts which side a developer will change.

### 3.2 Specification inference, contract quality and repair

A second line of work improves the contract. Respector generates REST specifications by static analysis and found many undocumented endpoints, parameters and responses, some of which developers confirmed as inconsistencies [P018]. RestPi infers path-sensitive types for REST APIs [P019]. DualMine combines static and dynamic evidence to discover constraints, validating each against the other [arXiv2609_27806]. Example-driven discovery infers specifications from API call examples [EdDouibi2017]. Work on wrapping REST APIs for LLM agents repairs documentation-detectable defects such as authentication, base URLs and undocumented headers [P032]. These approaches share an assumption: the contract is the artifact to be improved. Our data show that this assumption is right for most deliberate divergences and wrong for almost all accidental ones.

API evolution research explains why developers might prefer contract edits. Changing observable behaviour can break clients; a systematic review documents the breadth of this literature [Lamothe2021], and large-scale studies of web API evolution show how often published OpenAPI descriptions change [DiLauro2021]. Our two companion studies, under review and omitted for anonymity, examine how often REST services change observable behaviour without touching their contract, and whether access-control vulnerabilities are visible in or fixed through the contract. They use different items and different research questions; no item in this article is analysed there (overlap statement in Section 12).

### 3.3 Which artifact is wrong? Inconsistency resolution in other artifact pairs

The question "when two artifacts disagree, which one is wrong?" has been studied for several artifact pairs outside REST. For **tests and code**, Hao et al. classify whether a failing test reveals a product bug or is simply obsolete [Hao2013], and test-repair tools such as ReAssert propose changes to the test rather than the code [Daniel2009]. For **comments and code**, @tComment detects inconsistencies between Javadoc comments and method behaviour and reports whether the comment or the code was at fault [Tan2012]; Wen et al. study code–comment inconsistencies at scale [Wen2019]; and just-in-time detectors flag comments made stale by a code change [Panthaplackel2021]. For **API documentation and code**, Zhou et al. detect directive defects, such as undocumented parameter constraints, by analysing both [Zhou2017], and Aghajani et al. catalogue documentation issues reported by practitioners [Aghajani2019]. For **issue reports**, Herzig et al. showed that many reports filed as bugs in issue trackers are not bugs, and that this misclassification distorts downstream analyses [Herzig2013]; bug-triage research more generally assigns reports to developers or components [Anvik2006].

Our study borrows the question from this literature but differs in three ways. The artifact pair is a machine-readable contract and its implementation, where either side can be the reference. The outcome is the developer's own repair choice on real fixes, not an expert's judgement. And the predictor is a property judged from the parent state alone, so the study tests whether intent is recoverable *before* the fix.

### 3.4 Failure diagnosis and triage in REST testing

FDRRestTest diagnoses failed requests into seven categories and repairs the *test*, by substituting values, inserting prerequisites or reordering calls; it does not attribute failures to the specification or the implementation. RESTifAI [arXiv2512_08706] and LLM test-amplification studies label failing tests by hand as Bug, Enhancement or Invalid; some "Invalid" cases are business rules missing from the contract, which shows that the distinction matters and is still made manually. Practitioner drift tools compare live traffic with the OpenAPI document and propose patches, leaving a human to decide whether the drift is intended. That decision is the one we study.

### 3.5 LLMs as annotators and measurement instruments

LLMs are increasingly used to annotate research data. In social science, Gilardi et al. reported that ChatGPT outperformed crowd workers on several text-annotation tasks [Gilardi2023]. In software engineering, Ahmed et al. asked whether LLMs can replace manual annotation of SE artifacts and found that model–model agreement can indicate when LLM labels are safe to use, while warning that some tasks still need humans [Ahmed2025]. Research on LLM-as-a-judge documents position, verbosity and self-enhancement biases [Zheng2023]. Sallou et al. discuss threats specific to using LLMs in SE research, including closed models, non-determinism and data leakage [Sallou2024], and recent guidelines for empirical SE studies involving LLMs call for reporting model versions, prompts, and human validation of LLM-produced labels [Baltes2026]. Our design follows these recommendations where it can: role separation, blinding, hash-frozen prompts, two model families, and a pre-registered human validation. We report intra-model consistency, inter-model agreement and human reliability as distinct quantities, because agreement between two sessions of one model is closer to test–retest consistency than to inter-rater reliability.

### 3.6 Leakage and contamination in evaluation

Data leakage, where information about the outcome enters the predictors, is a recognised cause of irreproducible results in machine-learning-based science [Kapoor2023]. In our setting the main channel is *authoring leakage*: the miner who writes a divergence description knows how it was fixed. A second channel is *contamination*: models may have seen the repositories, and even the fixes, during training. Golchin and Surdeanu propose methods to detect such contamination [Golchin2024], and Sainz et al. argue that contamination should be measured per benchmark [Sainz2023]. We address authoring leakage directly (Sections 7.1–7.3) and contamination only partly: an open-weight replication and a pre-registered memorisation probe study, including a split by fix date relative to model release, are in progress (Sections 7.4 and 10.2).

### 3.7 Pre-registration in software engineering

Pre-registration separates hypothesis-testing from hypothesis-generating research and is now offered as registered reports by several SE venues [Ernst2023]. We pre-registered every confirmatory test, froze plans and scorers by SHA-256 hash before the data they evaluate existed, and report every amendment with its timing. Our analysis of threats follows the usual taxonomy of Wohlin et al. [Wohlin2012].

### 3.8 Gap

We found no work that (1) predicts which artifact a developer will repair when a REST contract and its implementation disagree, (2) evaluates such a prediction against real developer fixes, or (3) identifies a property of the divergence, judged before the fix, that explains the repair direction. This article addresses all three, and evaluates how robust the answer is to the way it was measured.

---

## 4 Study Design

### 4.1 Overview: three phases

The study grew in stages, and we report it as three phases with different evidential status (Figure 1). Appendix A maps every study to its internal experiment identifier and frozen files.

- **Phase I: exploration (not confirmatory).** A fuzzing pilot on four systems under test (SUTs) with injected contract and code faults (RQ1); two pre-registered triage benchmarks, one with injected faults and one with 18 real fixes (RQ4); and post-hoc coding of the first 25 real-fix items, from which the kind hypothesis was formed. Nothing from Phase I enters the confirmatory tables.
- **Phase II: confirmation (pre-registered).** Four disjoint samples of real contract-alignment fixes, S1–S4, mined after the hypothesis was frozen (RQ2). S1, S3 and S4 have their own pre-registered kind × direction test. S2 extends S1's frozen pool; its pre-registered test is the direction-blind test pooled with S1 (Section 7.2), and its miner-text table is descriptive. S1–S4 also carry pre-registered triage tests (pooled for S1 + S2; RQ4). Two pre-registered measurement-robustness studies run inside this phase: a direction-blind re-description of S1 and S2, and a re-coding of S1–S3 by a second model family.
- **Phase III: robustness and generalisation.** S5, the fifth disjoint sample with its own pre-registered test, comes from 20 repositories selected mechanically and never used before (RQ3d). A second pre-registered direction-blind re-description, with a stricter cue-free wording rule, covers S3–S5 (RQ3a). Post-hoc analyses, labelled as such, re-analyse all disjoint data with a random-effects meta-analysis and a cluster bootstrap, test a trivial error-mention baseline, stratify by causal vocabulary and miner confidence, and report the full selection funnel (RQ2, RQ3c). Three pre-registered studies are in progress: a human validation of the kind codes, an open-weight model replication, and a memorisation probe study with the open models (RQ3b).

**Figure 1 (specification).** Study overview.

```text
+------------------------------------------------------------------------------------------+
| PHASE I  EXPLORATION (not confirmatory)                                                  |
|  [Pilot: 4 SUTs, spec & code mutants, Schemathesis + EvoMaster] --> RQ1                   |
|  [Triage benchmark: injected faults] --> [Triage benchmark: 18 real fixes] --> RQ4        |
|  [Post-hoc kind coding of first 25 real-fix items] --> hypothesis H: kind -> direction    |
+-------------------------------------------+----------------------------------------------+
                                            | H frozen (SHA-256) before new mining
                                            v
+------------------------------------------------------------------------------------------+
| PHASE II  CONFIRMATION (pre-registered, disjoint samples)                                |
|  [S1: 45 items, 15 repos] [S2: 41 items, 8 repos] [S3: 40 items] [S4: 36 items, cap 2/fix]|
|     |  blind GPT coders (2 per sample)        |  per-sample Fisher test  --> RQ2          |
|     +--> [Blind re-description I: S1+S2, direction-blind writer + matcher] --> RQ3a       |
|     +--> [Cross-family re-coding: Claude coders on S1-S3; also S4, S5] --> RQ3b           |
|     +--> [Triage: hybrid (S1+S2), fallback (S3), rule vs LLM (S4, S5)] --> RQ4            |
+-------------------------------------------+----------------------------------------------+
                                            v
+------------------------------------------------------------------------------------------+
| PHASE III  ROBUSTNESS AND GENERALISATION                                                 |
|  [S5: 61 items, 15 of 20 new repos, mechanical selection] --> RQ2, RQ3d                  |
|  [Blind re-description II: S3-S5, cue-free wording, pre-registered] --> RQ3a              |
|  [Post-hoc re-analysis: random-effects MA, MH, cluster bootstrap, trivial baseline,       |
|   cue stratification, selection funnel, miner confidence, contract style] --> RQ2, RQ3c   |
|  [Human validation, 120 items, pre-registered] ...... PENDING --> RQ3b                    |
|  [Open-weight replication, 222 items, pre-registered] PENDING --> RQ3b                    |
|  [Memorisation probes + post-release split, pre-registered] PENDING --> contamination     |
+------------------------------------------------------------------------------------------+
Arrows: data or hypotheses flowing forward. Dotted (......): pending.
```

### 4.2 Mining real contract-alignment fixes

**Repositories.** We used bare, read-only clones of open-source REST services written in Java, Kotlin or Go. Each has a contract surface: a checked-in OpenAPI or Swagger file, or springdoc, Swagger or JAX-RS annotations. Upstream code was never executed.

**Candidates.** Candidate commits touch the contract surface and/or the behaviour surface of the same operation, and carry a correction cue in the message (for example `swagger`, `openapi`, `spec`, `required`, `status code`, `nullable`, `align`, `fix`, `correct`). Merges, mass reformatting, dependency bumps and additions of new endpoints are excluded. Candidates were ranked deterministically by cue strength and by whether an operation-specific path is present; the ranking gives no bonus to either direction. Each candidate pool was hash-frozen before review. From the second confirmatory mining round on, a precise path filter excluded CI, configuration and workflow YAML files.

**Review and acceptance.** A miner reviewed candidates in rank order, without direction targets or quotas, until a fixed number of items or a per-repository budget was reached. A commit was accepted only if it resolved a specific, pre-existing mismatch between contract and behaviour for an existing operation. New features with their documentation were rejected, and so were changes that moved both artifacts to a new behaviour (`BOTH_CHANGED_TO_NEW_BEHAVIOUR`). For each mismatch resolved by an accepted fix, the miner wrote one item: a neutral proposition from the parent state only, with parent-side locators and no mention of which side changed, plus the repair direction and a confidence score (1–3). The miner was a Codex agent (GPT family) that did not know the hypotheses.

**Caps.** At most 6 items per repository in the first round, and a combined cap of 10 per repository from S2 on. S4 added a per-fix cap of 2 items. S5 drew a new frozen pool from 20 repositories selected by metadata only: a checked-in OpenAPI document, Java, Kotlin or Go, at least 300 commits and an OSI licence. S5 reviewed candidates round-robin across repositories and checked the licence at each item's parent commit.

**Resulting corpus.** Table 1 summarises the five confirmatory samples. Together they contain 223 items (SPEC 124, IMPL 98, BOTH 1) from 149 fix clusters in 36 repositories. The 25 Phase I items bring the corpus to 248 items from 174 fixes in 40 repositories. Items are concentrated: 93 of the 149 fix clusters are singletons, the largest has 9 items, and 14 of the 36 repositories contribute 10 items each (the cap) while the median repository contributes 5. Of the 223 items, 68 have a code-first contract surface (annotations) and 155 a design-first one (a checked-in specification file).

**Table 1.** Confirmatory samples (disjoint items). Kinds are the final GPT-family kinds; D/A/U = DELIBERATE/ACCIDENTAL/UNCLEAR.

| Sample | Role | Items | SPEC/IMPL/BOTH | Fix clusters | Repos | Kinds D/A/U |
|---|---|---|---|---|---|---|
| S1 | first confirmatory sample | 45 | 26/18/1 | 36 | 15 | 33/11/1 |
| S2 | extension of S1's pool | 41 | 23/18/0 | 26 | 8 | 28/13/0 |
| S3 | new mining round | 40 | 21/19/0 | 21 | 8 | 24/13/3 |
| S4 | fix-capped (≤ 2 items per fix) | 36 | 20/16/0 | 24 | 6 | 17/19/0 |
| S5 | 20 new repositories, mechanical selection | 61 | 34/27/0 | 42 | 15 | 43/18/0 |
| **All** | | **223** | **124/98/1** | **149** | **36** | **145/74/4** |

### 4.3 Packages, roles and blinding

**Packages.** Each item package contains only the parent state: a contract excerpt and at most 8 implementation files. It contains no fix, commit message, date, SHA or history.

**Roles.** Every role was a fresh LLM session confined to one package directory (Table 2). Coders, labellers, writers and matchers did not know the hypotheses or the directions. GPT-family roles ran as Codex sessions (gpt-6.1-sol, high reasoning effort); Claude-family roles ran as fresh-context Claude Sonnet subagents. We did not record snapshot identifiers beyond these product names (Section 10.4).

**Table 2.** Roles. "Hypothesis" and "direction" state whether the role knew them.

| Role | Hypothesis | Direction | Sees |
|---|---|---|---|
| Miner | no | yes (writes the key) | repository history |
| Kind coder (two per sample and family) | no | no | proposition + package |
| Proposition-only coder | no | no | proposition only |
| Direction-blind writer | no | no | operation + package |
| Matcher | no | no | the writer's and the miner's propositions |
| Triage labeller | no | no | proposition + package |

**Protocol controls.** Every plan, task text, package tree and scorer was SHA-256 frozen and committed before the run that used it; every freeze was re-verified before scoring. Boundary compliance was audited in every log or transcript; all incidents (listing another coder's file *names*, comparing files across items within a batch, wrong-path probes) are disclosed in the per-study results and none exposed a direction or a hypothesis. One frozen scorer received a one-line mechanical fix (a CSV field-size limit) after it crashed on first load and before it printed any result; it is the only post-freeze change to a scorer.

### 4.4 Measures

**Final kind.** Two coders of the same family code each item independently. If they agree, that is the final kind; otherwise the item is UNCLEAR and excluded from the 2 × 2 tables (and reported).

**Repair direction.** SPEC or IMPL, from the miner's key. The single BOTH item is excluded from the primary analyses. Its GPT final kind is UNCLEAR, so counting it as SPEC or as IMPL leaves every GPT-kind table unchanged. Its Claude final kind is ACCIDENTAL: counted as IMPL it would make S1's Claude accidental arm 0/12, counted as SPEC 1/12; the Claude-kind tables exclude it.

**Agreement.** We report Cohen's κ and keep three quantities apart: *intra-model consistency* (two sessions of the same model family), *inter-model agreement* (final kinds of two families), and *human reliability* (pending, Section 7.4).

### 4.5 Analyses

**Pre-registered per-sample tests.** For each sample, a one-sided Fisher exact test of P(SPEC | DELIBERATE) > P(SPEC | ACCIDENTAL) at α = 0.05, with Wilson 95% intervals for proportions and Haldane–Woolf intervals for odds ratios. Each plan states a minimum arm size below which the verdict is INSUFFICIENT; the minimum was 8 items per arm in S1, S3 and both direction-blind re-descriptions, 5 in S4, S5 and the cross-family re-coding, and 10 in the two pending studies (Appendix A, Table A2). The inconsistency arose because thresholds were set per plan; all verdicts follow the threshold frozen in the corresponding plan. Cluster-level tables, in which each fix cluster takes its majority kind and majority direction and ties are dropped, were part of the pre-registered primary PASS criterion in S4, S5 and the cross-family re-coding. The S3 cluster table was computed post hoc; S1 and S2 have none.

**Primary summary for this article (post hoc).** Per-sample tests treat items as independent and give enormous odds-ratio intervals when a cell is zero. For the journal version we therefore summarise the five disjoint samples with (A) a DerSimonian–Laird random-effects meta-analysis of the per-sample Haldane-corrected log odds ratios, with τ², I² and Cochran's Q [DerSimonian1986, Higgins2002]; (B) a Mantel–Haenszel fixed-effect odds ratio; and (C) a repository-cluster bootstrap of the pooled risk difference P(SPEC | DELIBERATE) − P(SPEC | ACCIDENTAL), resampling repositories within each sample (5,000 replicates, seed 20261203). These analyses were specified after the samples were scored and are labelled post hoc. The bootstrap respects clustering of items within repositories *within* a sample; 13 repositories appear in more than one of S1–S4 (Section 10.3) and are resampled as separate clusters in each, so the interval does not account for dependence across samples. A mixed-effects logistic regression with random intercepts for repository and fix cluster was prepared before it was run; it turned out to be degenerate, and we report a penalised fix-level model as a post-hoc check (Section 6.3).

**Overlap.** Robustness studies re-describe or re-code items of S1–S5; they are measurement checks, not new samples. We never add their counts to the counts of the samples they re-use.

**Triage metrics.** Macro-F1 over SPEC and IMPL, with any other label or an abstention counted as a miss; decided accuracy and coverage are reported alongside, because macro-F1 penalises abstention by construction. Pre-registered comparisons between methods used exact sign or McNemar tests on discordant items.

**Multiplicity.** The kind association is tested once per sample and family, and every such test passed whenever its arms met the minimum size; no correction changes that. For the triage comparisons we apply Holm's procedure post hoc (Section 8).

---

## 5 RQ1: How Visible Are Divergences, and Is Single-Sided Blame Adequate?

*Phase I, exploratory. Details: Appendix A (pilot).*

**Setup.** The pilot used four Java SUTs from the EMB benchmark (scout-api, swagger-petstore, market and cwa-verification) with OpenAPI 3.0 or Swagger 2.0 contracts of 5 to 49 operations. We injected four classes of contract faults with a mutation tool: tightening a request constraint (REQUEST_STRICT), loosening one (REQUEST_LOOSE), changing a response schema (RESPONSE_ORACLE) and changing method semantics (METHOD_SEM). We also injected code faults. Schemathesis 3.39.16 was the main fuzzer (300 s budget, at most 100 examples per operation, seeds 1–3), with full exchange logging; EvoMaster 6.2.0 in black-box mode served as a second fuzzer. A mutated operation's signal was counted as clearing the noise floor if the number of new violation fingerprints on that operation exceeded the maximum observed across unmutated baseline replicates with the same configuration.

**Findings.**
- *Contract faults are often invisible to positive-only fuzzing.* Replay of recorded traffic and negative data generation expose them, but with noise. In fresh runs, a mutated operation's expected signal cleared the noise floor in 34 of 61 runs; for REQUEST_LOOSE, in only 6 of 25.
- *Code faults surface reliably.* Across 12 code mutants, 25 of 31 paired-seed runs cleared the noise floor.
- *The pattern is fuzzer-independent at the fault-class level.* In controlled cells with the same mutation set, EvoMaster detected 20/26 and Schemathesis 19/26.
- *Single-sided blame is inadequate.* Two LLM labellers (Claude, and a blind Codex labeller) labelled the 161 baseline violations of the unmodified SUTs (pooled agreement before adjudication κ 0.73). The project supervisor adjudicated disagreements; the labelling notes record this adjudication as human, but one later relabel was delegated to an LLM agent and 11 labels were applied by rule without item-level review. Of the 112 decidable ones, 30 (27%) required changes to both the contract and the code.
- *The oracle is itself a source of error.* 26 of 161 baseline violations (16%) were caused by the test harness or checker, for example unsupported body formats or unenforced integer formats.

**Answer to RQ1.** Schema-based fuzzers do surface contract–implementation divergences, but which ones they surface depends on the fault class, the data generation mode and the fuzzer; the oracle produces false alarms; and a substantial share of real divergences in the pilot SUTs needed both sides changed. The remainder of the study concerns divergences that were resolved by changing one side. Section 7.5 shows how large the excluded BOTH class is among real fixes.

---

## 6 RQ2: Does Divergence Kind Predict the Repair Direction?

### 6.1 Origin of the hypothesis (Phase I)

In the first real-fix triage benchmark (Section 8.1), both the LLM and the codebook failed on two items where a lenient contract (an optional field, a default) met deliberately strict code and the developer tightened the contract. Post-hoc coding of the 25 Phase I items, done by the LLM supervisor with knowledge of the directions, suggested a general pattern: deliberate divergences were repaired in the contract, accidental ones in the code. When the blind coders of S1 later coded these 25 items alongside S1 (without knowing which were which), they gave 11/15 vs 0/10. Because the hypothesis was formed on these items, they are exploratory only. The hypothesis H-kind was frozen before any confirmatory sample was mined:

> **H-kind.** P(SPEC | DELIBERATE) > P(SPEC | ACCIDENTAL).

### 6.2 Per-sample confirmatory tests

Table 3 gives the result for each sample with the GPT-family coders who coded it first. Every pre-registered per-sample test (S1, S3, S4, S5) passed; S2 is reported descriptively here and tested pooled with S1 in Section 7.2.

**Table 3.** Kind × direction per confirmatory sample (GPT-family final kinds; item level). OR: Haldane–Woolf. Fisher one-sided p as pre-registered. Clusters: majority rule; part of the pre-registered PASS criterion in S4 and S5, post hoc in S3ᵇ.

| Sample | DELIBERATE → SPEC | ACCIDENTAL → SPEC | OR [95% CI] | p | Clusters |
|---|---|---|---|---|---|
| S1 | 26/33 = 0.79 | 0/11 | 81.3 [4.3, 1545.3] | 4 × 10⁻⁶ | — |
| S2 | 23/28 = 0.82 | 0/13 | 115.4 [5.9, 2252.0] | 4.9 × 10⁻⁷ ᵃ | — |
| S3 | 19/24 = 0.79 | 2/13 = 0.15 | 16.3 [3.1, 86.0] | 2.7 × 10⁻⁴ | 7/11 vs 1/9, p = 0.025 ᵇ |
| S4 | 17/17 = 1.00 | 3/19 = 0.16 | 165.0 [7.9, 3444.6] | 1.3 × 10⁻⁷ | 11/11 vs 2/13, p = 3.1 × 10⁻⁵ |
| S5 | 33/43 = 0.77 | 1/18 = 0.06 | 37.2 [6.1, 226.5] | 2.2 × 10⁻⁷ | 22/29 vs 1/13, p = 4.7 × 10⁻⁵ |
| **Pooled (descriptive)** | **118/145 = 0.81** | **6/74 = 0.08** | | | |

ᵃ S2 has no pre-registered test of its own. Its pre-registered confirmatory test is the direction-blind test pooled with S1 (Section 7.2). The miner-text coding shown here was reported descriptively in the hybrid-triage study.
ᵇ Post hoc (exploratory analysis of S3); the S3 cluster sensitivity frozen before the blind runs concerned the triage tests only.

In S1, the sensitivity analyses pre-registered with the test also held: restricted to the miner's highest confidence (12/16 vs 0/5) and excluding items cross-flagged with another item (19/24 vs 0/10). So did a descriptive popularity split (repositories below 500 stars: 12/16 vs 0/6; at or above: 14/17 vs 0/5). Leaving out any single repository, the largest p was 6.7 × 10⁻⁵ in S1 and 8.7 × 10⁻⁶ in S5.

### 6.3 Size of the association across samples

Figure 2 (specification below) replaces the earlier plot of overlapping rows with a forest plot of the five disjoint samples. Table 4 gives the summaries.

**Table 4.** Pooled association over the five disjoint samples (223 items, 36 repositories, 149 fix clusters). *Post hoc.*

| Kinds from | Random-effects OR [95% CI] | τ² | I² | Q (df 4) | Mantel–Haenszel OR | Pooled table | Risk difference | Cluster-bootstrap RD 95% CI | Cluster-bootstrap OR 95% CI |
|---|---|---|---|---|---|---|---|---|---|
| GPT family | 40.3 [14.9, 109.4] | 0.000 | 0% | 2.67 | 83.4 | 118/145 vs 6/74 | 0.733 | [0.618, 0.833] | [18.9, 204.8] |
| Claude family | 98.2 [29.4, 327.9] | 0.000 | 0% | 2.22 | 346.8 | 118/138 vs 2/74 | 0.828 | [0.732, 0.906] | [60.6, 1153.7] |

**Figure 2 (specification).** Forest plot; one row per disjoint sample (S1–S5), x-axis log odds ratio (Haldane-corrected), point estimate and 95% CI from Table 3 (GPT kinds) as filled squares and the Claude-kind estimates (S1 81.3, S2 208.1, S3 34.3, S4 385.0, S5 196.4) as open squares; diamond for the random-effects estimate. A second panel shows the risk difference with the cluster-bootstrap interval. Re-descriptions and re-codings (Section 7) are shown in a separate panel, not as rows of the forest plot.

The five samples point the same way, and there is no detectable heterogeneity (I² = 0%, Q = 2.67 on 4 degrees of freedom). With five samples and wide per-sample intervals, Q has little power, so this means only that we found no evidence of disagreement. On the probability scale, a deliberate divergence was repaired in the contract with probability about 0.81, an accidental one with probability about 0.08, and the bootstrap that resamples repositories within samples places the difference between 0.62 and 0.83. The odds-ratio intervals remain wide because the accidental-SPEC cell is small, but the risk difference, which is the more interpretable quantity, is estimated with reasonable precision.

**Model-based check (post hoc).** The planned mixed-effects logistic regression (direction ~ kind, random intercepts for repository and fix cluster; 219 kind-decided items, 35 repositories, 147 fixes with GPT kinds) is degenerate. Repair direction is a fix-level attribute: none of the 147 fixes contains items with different directions, so the fix intercept separates the outcome almost perfectly (fix-cluster SD ≈ 49 on the logit scale) and the maximum-likelihood odds ratio has no meaning. Adding weakly informative priors (normal, SD 2.5 for fixed effects, 10 for the intercept) does not remove the degeneracy at item level. We therefore fitted a penalised model at the level at which direction varies: one row per fix with its majority kind, a random intercept for repository and sample as a fixed effect. With GPT kinds, 71 of 92 deliberate fixes were repaired in the contract against 4 of 55 accidental fixes, OR 103.8 [22.2, 485.5] (95% Wald interval); with Claude kinds, 72/90 vs 2/54, OR 190.6 [35.1, 1034.9]. These estimates agree in direction and significance with Table 4. They are larger because the accidental arm is nearly separated, and we keep the meta-analysis and the bootstrap as the primary summary.

The pre-registered per-sample tests and the post-hoc pooled summary answer different questions. The per-sample tests are the confirmatory evidence; each sample could have failed on its own. The pooled summary describes how large the association is when the clustering of items in repositories is respected.

### 6.4 The two arms are asymmetric

The rule "ACCIDENTAL → IMPL" was correct for 68 of 74 accidental items (0.92) pooled over the five samples, and for 44 of 50 (0.88 [0.76, 0.94]) in S3–S5, the samples that first contained exceptions. The rule "DELIBERATE → SPEC" was correct for 118 of 145 deliberate items (0.81); in S5 alone, 33/43 (0.77 [0.62, 0.87]). In other words, accidental divergences are almost always repaired in the code, while roughly one deliberate divergence in five is nonetheless repaired in the code. The 6 accidental items repaired in the contract come from 4 fix clusters in 3 samples; the 27 deliberate items repaired in the code come from 21 clusters. Section 9.3 examines both groups.

### 6.5 Contract specificity (secondary, partly exploratory)

The secondary hypothesis that divergences against *generic* contract statements are repaired in the contract more often than those against *specific* ones passed in S1 (15/18 vs 11/26, p = 0.007). Over S3–S5 (post hoc, GPT coders) it was 37/43 vs 36/79 (p = 7.6 × 10⁻⁶), but the effect was unstable: significant in S3 and S4, not in S5, and reversed in S4 with Claude coders. Within deliberate divergences it shrank to 37/40 vs 30/39 (p = 0.052). Specificity therefore largely overlaps with kind. We report it as a weaker, partly redundant signal and do not use it further.

**Answer to RQ2.** Yes. In five disjoint samples (four with their own pre-registered test, and S2 tested pooled with S1), deliberate divergences were repaired in the contract far more often than accidental ones; the pooled odds ratio is about 40 with no detectable heterogeneity, the risk difference is about 0.73 with a within-sample repository bootstrap, and a penalised fix-level model agrees. The association is asymmetric: accidental → code is close to a rule, deliberate → contract is a strong tendency.

---

## 7 RQ3: Is the Association an Artefact of the Measurement?

### 7.1 What the miner's wording contains (RQ3a)

The propositions coded in Table 3 were written by a miner who knew the repair direction. Two observations show that this matters.

*The kind is recoverable from the wording alone.* In S1, a coder who saw only the one-line proposition, without any files, reproduced the final kind of all 44 primary items (κ = 1.000) and therefore the same 26/33 vs 0/11 table. This control was added after the primary result, but its analysis and interpretation rule were frozen before it ran. It shows that, for these items, the association cannot be attributed to reading code. It leaves two explanations: kind is an inherent property of the described behaviour, or the miner phrased the behaviour in a way that encodes the direction. By contrast, the proposition-only coder did *not* reproduce contract specificity (κ 0.371; GENERIC 5/6 vs SPECIFIC 21/38, p = 0.20), so reading the contract did add information there.

*The wording carries causal and omission vocabulary* (post hoc). We counted propositions containing omission or causal cues (for example *omit*, *never*, *missing*, *without*, *unhandled*, *does not handle/set/check*, *null*, *exception*). Cues appeared in 44 of 74 accidental propositions (59%) but in 33 of 145 deliberate ones (23%). They also appeared in 47 of 98 IMPL-direction propositions (48%) against 33 of 124 SPEC-direction ones (27%), which is consistent with direction-aware phrasing. Nevertheless, among the 142 propositions without any cue the association remained strong: 88/112 vs 3/30 (OR 28.4 [8.6, 94.1]). With Claude kinds it was 87/106 vs 2/30 (OR 51.2 [12.8, 203.9]).

These observations motivated two pre-registered re-descriptions.

### 7.2 Direction-blind re-description of S1 and S2 (pre-registered)

**Design.** A writer who knew neither the direction nor the miner's text received only the operation and the parent package and wrote its own proposition, or NONE if it found no mismatch. A matcher compared each writer proposition with the miner's and judged whether they described the SAME divergence, a PARTIAL overlap, a DIFFERENT divergence, or NONE. Fresh coders then coded the writer's propositions with the files. The primary population is SAME items with SPEC or IMPL truth.

**Results.** On S1, the kind code was unchanged on all 35 SAME items, but the accidental arm had only 6 items (22/29 vs 0/6, p = 0.0011), below the pre-registered minimum of 8, so the verdict was INSUFFICIENT. A single further look, disclosed as an amendment decided after this result, added S2 under the identical pipeline. Pooled over S1 and S2, the pre-registered test passed: 39/48 = 0.81 [0.68, 0.90] vs 0/10 [0.00, 0.28], OR 87.3 [4.7, 1626], p = 1.8 × 10⁻⁶. Sensitivity analyses also held (SAME + PARTIAL: 43/54 vs 0/11; all non-NONE: 47/68 vs 1/12, p = 0.0001). Excluding the three items whose licence status is closest to a repository's later restrictive licence leaves 37/46 vs 0/10 (p = 2.6 × 10⁻⁶).

**Observations.**
- In S2, a coder reading the blind writer's propositions *without* files agreed with the final code at only κ 0.488 (against 0.956 for S1 together with the 25 Phase I items). In two S2 items, coding from the miner's text alone would have put a SPEC item into the accidental arm, and the coders reading the code corrected both. The files therefore mattered.
- The blind writer described a *different* divergence for 5 of the 11 accidental S1 items, and wrote NONE for 4 S2 items that were all accidental. A post-hoc test on S1 suggested that blind readers miss accidental divergences more often; the pre-registered replication on S2 did not confirm it (5/11 vs 8/26, p = 0.31), and we retract the claim. Counted descriptively with NONE as a miss, the S2 figures are 9/15 vs 8/26.

### 7.3 Cue-free, direction-blind re-description of S3–S5 (pre-registered)

The re-description above covered only S1 and S2. S3–S5 were coded from miner propositions, which left the later replications exposed to authoring leakage. We therefore repeated the design on all 137 S3–S5 items with a stricter wording rule: the writer had to describe only externally observable behaviour (what the implementation returns, accepts, rejects, sets or serialises) and was forbidden a lexicon of causal and omission words (*omit\**, *never*, *missing*, *lack\**, *ignor\**, *forg\**, *fail\**, *without*, *unhandled*, *does not handle/check/set/map/validate/read*, *no mapping/handler/check/validation*, *null*, *exception*, *crash\**, *error-prone*, *oversight*, *cause*, *because*, *since*; literal status codes such as "500" were allowed). The matcher task and the coder task were reused verbatim. Two matchers worked independently; the primary match is the first matcher's. All roles were fresh-context Claude Sonnet sessions, because the GPT-family tool was unavailable at the time; this is a pre-registered limitation.

**Pre-registered hypotheses** (named H-E14-1 and H-E14-2 in the frozen plan; Appendix A). H-blind-1: in SAME items, P(SPEC | DELIBERATE) > P(SPEC | ACCIDENTAL), requiring a one-sided Fisher p < 0.05, a repository-cluster bootstrap 95% interval of the risk difference that excludes 0 (2,000 resamples), and both arms ≥ 8. H-blind-2: at most 10% of the writer's propositions contain a banned cue, by a frozen regular expression.

**Results (Table 5).** The writer wrote NONE for 5 of 137 items. The matchers agreed at κ 0.960 (first matcher: SAME 75, PARTIAL 3, DIFFERENT 54, NONE 5) and the coders at κ 0.981 (final kinds of the 132 coded items: DELIBERATE 95, ACCIDENTAL 35, UNCLEAR 2). Only 5 of the 132 propositions (3.8%) contained a banned cue, and none of the SAME items did. For comparison, the miner's propositions for the same 75 SAME items contained a cue in 26 cases.

**Table 5.** Cue-free, direction-blind re-description of S3–S5. Fisher one-sided; RD = risk difference with repository-cluster bootstrap 95% CI.

| Analysis | DELIBERATE → SPEC | ACCIDENTAL → SPEC | p | RD 95% CI | Verdict |
|---|---|---|---|---|---|
| **H-blind-1, SAME (primary)** | **37/48 = 0.77** | **3/26 = 0.12** | **4.4 × 10⁻⁸** | **[0.37, 0.87]** | **PASS** |
| SAME or PARTIAL | 40/51 | 3/26 | 1.6 × 10⁻⁸ | [0.39, 0.87] | PASS |
| Both matchers SAME | 35/46 | 3/26 | 9.1 × 10⁻⁸ | [0.36, 0.86] | PASS |
| Cue-free propositions only | 37/48 | 3/26 | 4.4 × 10⁻⁸ | [0.37, 0.87] | PASS |
| S5 alone | 24/30 | 0/10 | 9.5 × 10⁻⁶ | [0.53, 1.00] | PASS |
| S3 alone | 7/12 | 0/2 | — | — | INSUFFICIENT |
| S4 alone | 6/6 | 3/14 | — | — | INSUFFICIENT |
| H-blind-2, banned-cue share | 5/132 = 3.8% | | | | PASS (≤ 10%) |

On SAME items, the new kinds agreed with the original GPT-family kinds on 69 of 74 decided items (κ 0.850). The kinds were therefore not an artefact of the miner's causal wording.

**Post-hoc checks.**
- *The SAME filter does not select by direction*: 40 of 75 SPEC items (53%) and 35 of 62 IMPL items (56%) were SAME.
- *All coded items, regardless of match*: 62/95 vs 9/35 (p = 5.9 × 10⁻⁵).
- *Negative control.* Where the blind writer described a DIFFERENT divergence from the one the developer repaired, we found no association: 22/44 vs 6/9 (one-sided p = 0.90; Haldane OR 0.5 [0.1, 2.2]). The accidental arm has only 9 items, so this null result is weak. It is consistent with kind predicting the direction of *the repaired divergence itself*, rather than a repository-level tendency or a wording artefact that would attach to any divergence described in the same package, but it does not show this.

**An elicitation property.** For 62 of the 137 items (45%), the blind reader of the parent state did not describe the divergence the developer later repaired: it described a different one in 54 items (39%), only a partly overlapping one in 3, and none in 5. A pipeline that discovers divergences by static reading will therefore find many divergences that nobody fixed, and we found no evidence that their kind predicts anything about the fix that was made. This is a property of the elicitation step, not of the association, and it matters for tools (Section 9.1).

### 7.4 The coding instrument: consistency, cross-family agreement and human validation (RQ3b)

Table 6 separates the three kinds of agreement. Within-family agreement was high throughout, and several pairs agreed perfectly. Because two sessions of one model share their errors, we read these values as intra-model consistency, not as reliability.

**Table 6.** Agreement on divergence kind (Cohen's κ).

| Data | Intra-model, GPT family | Intra-model, Claude family | Inter-model (final kinds) | Proposition-only vs final |
|---|---|---|---|---|
| S1 | 0.942 (44/45) | — | — | 1.000 (miner text) |
| S2 | 1.000 (41/41) | — | — | — |
| S1 + 25 Phase I items, blind re-description | 1.000 (67/67) | — | — | 0.956 |
| S2, blind re-description | 0.895 | — | — | 0.488 |
| S3 | 0.853 | — | — | — |
| S1–S3 re-coded | — | 0.912 | 0.960 (116/118) | — |
| S4 | 1.000 | 0.889 | 1.000 (34/34) | — |
| S5 | 1.00 | 0.89 | 0.88 (55/58) | — |
| S3–S5, cue-free re-description | — | 0.981 | 0.850 vs original GPT kinds (69/74) | — |
| Human A vs B (120 items) | [[PENDING-HV: κ A–B, 3 categories, cluster-bootstrap 95% CI]] | | | |
| Human consensus vs LLM | [[PENDING-HV: κ human vs GPT final kinds; κ human vs Claude final kinds]] | | | |
| Open-weight pair | [[PENDING-OM: within-pair κ; κ vs GPT final kinds]] | | | |

**Cross-family re-coding (pre-registered).** Two Claude coders re-coded all 125 confirmatory items of S1–S3 (the BOTH item excluded). The association held: 67/81 vs 1/39 (p = 2.1 × 10⁻¹⁸; clusters 38/51 vs 1/30, p = 7.1 × 10⁻¹¹). In S4 and S5, Claude coders were part of the original pre-registration: 17/17 vs 1/17 (p = 7.7 × 10⁻⁹) and 34/40 vs 0/18 (p = 3.0 × 10⁻¹⁰; clusters 23/28 vs 0/12, p = 1.1 × 10⁻⁶). Cross-family agreement was 0.88–1.00. Both families read the same miner propositions, so this agreement cannot by itself rule out a shared textual cue; the direction-blind re-descriptions (Sections 7.2–7.3) address that cue.

**Human validation (pre-registered, in progress).** Two trained annotators, software engineers or graduate students familiar with REST and OpenAPI, independently code 120 items drawn from the 222 SPEC/IMPL confirmatory items by stratified random sampling with proportional allocation per sample, after a 10-item calibration round on separate items. They see only the proposition, the contract excerpt and the implementation files, under shuffled identifiers, and never the direction, the LLM codes or the hypotheses. Disagreements are adjudicated without directions. The pre-registered hypotheses are: human κ ≥ 0.60 (H-HV-1); the association holds with human consensus kinds (one-sided Fisher p < 0.05 and cluster-bootstrap RD interval excluding 0; INSUFFICIENT if an arm has fewer than 10 items) (H-HV-2); and κ ≥ 0.60 between the human consensus kinds and the GPT final kinds (H-HV-3; κ against the Claude kinds is descriptive).
- H-HV-1: [[PENDING-HV: κ A–B = …, 95% CI […]; verdict]]
- H-HV-2: [[PENDING-HV: P(SPEC|DELIBERATE) …/… vs P(SPEC|ACCIDENTAL) …/…; p; RD CI; verdict]]
- H-HV-3: [[PENDING-HV: κ human–GPT = …; κ human–Claude = …; verdict]]
- Descriptive: [[PENDING-HV: confusion matrices; rule precision under human kinds; specificity κ; per-sample breakdown]]

The human annotators read the miner's propositions, as the LLM coders of Table 3 did; the direction-blind re-descriptions cover that channel for the LLMs only (Section 10.1).

**Open-weight replication (pre-registered, in progress).** All 222 SPEC/IMPL confirmatory items are re-coded with the same material and task text by a pair of open-weight models at temperature 0 with a fixed seed, in a non-agentic single-context mode. H-OM-1 tests the association with the open-model final kinds; H-OM-2 requires κ ≥ 0.60 against the GPT final kinds. The plan named a 70B-class primary pair (Qwen2.5-72B, Llama-3.3-70B) and a 30B-class fallback. **Deviation, recorded before any output:** the available hardware (a 15 GB GPU) fits neither, so the run uses `qwen2.5:14b-instruct` (4-bit quantisation) and `llama3.1:8b-instruct` (8-bit), below the pre-registered fallback tier, with a 45,000-character context budget instead of 60,000. Items, task text, scorer, hypotheses and decision rules are unchanged. Because these models are smaller than planned, a FAIL or INSUFFICIENT verdict may reflect model capacity rather than the absence of the effect; a 32B- or 70B-class run remains the stronger test.
- Context truncation: [[PENDING-OM: number of items truncated at 45,000 characters]]
- H-OM-1: [[PENDING-OM: …/… vs …/…; p; RD CI; verdict]]
- H-OM-2: [[PENDING-OM: κ vs GPT final kinds; κ vs Claude final kinds; verdict]]
- Prompt-variant pair: [[PENDING-OM: within-model κ across prompt variants a/b]]

**Memorisation probes (pre-registered, in progress).** A separate frozen plan tests whether the open models carry outside knowledge of the repairs. Without any item files, each model is asked for the repair direction given only the repository and operation; for the direction given the proposition with and without the repository name; and for the fix commit's subject line, again with and without the repository name. Memorisation is measured as above-majority accuracy without content (H-C1) and as the gain from adding the repository identity (H-C2, H-C3). The primary contamination-free test (H-C4) re-tests the association on items whose fix was committed after the release of the models involved, where recall is impossible for those models.
- H-C1 to H-C3: [[PENDING-CONTAM: direction-memory accuracy vs 0.559; named-minus-anonymised McNemar; subject-recall difference-in-differences; per-repository near-exact recall]]
- H-C4: [[PENDING-CONTAM: post-release items n; …/… vs …/…; p; RD CI; verdict]]
- A null result for these small open models would not carry over to the proprietary coders, whose training cut-offs we did not record.

### 7.5 Trivial cues, selection and contract style (RQ3c)

**A trivial textual baseline fails** (post hoc). If the association merely reflected that "server errors are bugs", a rule that predicts IMPL whenever the proposition mentions a server error or exception (5xx, *internal server error*, *exception*, *panic*, *null pointer*, *npe*, *stack trace*, *unhandled*, *crash*, or a literal 5xx status code) and SPEC otherwise should do about as well as the kind rule. Only 19 of 223 propositions contain such a mention. On the 219 items with a decided GPT kind, the error-mention rule reached macro-F1 0.422 (accuracy 0.557), against 0.841 (accuracy 0.849) for the kind rule; with Claude kinds, 0.423 against 0.891. Among items with *no* error mention, the association was 108/130 vs 6/71 (OR 48.6 [19.3, 122.6]); with Claude kinds, 108/125 vs 2/69 (OR 167.4 [43.0, 652.0]). Most accidental divergences in the corpus are not crashes: they are missing mappings, ignored parameters, wrong scopes or unset fields, which a status-code heuristic cannot see. A mechanically extracted, code-level operationalisation of kind, which Reviewer 1 suggested, remains future work (Section 10.2).

**Selection funnel** (post hoc, descriptive). Table 7 summarises the miner's decisions in the rounds that logged reason codes: 4,603 decisions on 4,498 unique candidates (in S4 and S5 an accepted candidate can carry extra per-operation rows for operations dropped by the fix cap). 134 candidates were accepted. The first mining round of S1 logged only a status: 892 candidates, 15 accepted, 674 rejected and 203 deferred. The most frequent rejection reasons were not contract-related (1,764 decisions), no mismatch in the parent (989), refactoring or renaming (677) and generated or documentation-only churn (348). 184 candidates were rejected as `BOTH_CHANGED_TO_NEW_BEHAVIOUR`: both artifacts were changed to a *new* behaviour. Whether these commits also resolved a pre-existing mismatch was not established; 135 of the 184 reason texts describe new behaviour and only 4 mention a mismatch, so most read as feature or behaviour changes rather than alignment fixes. A both-sided repair of a pre-existing mismatch was accepted, not rejected (the single BOTH item). The binary SPEC/IMPL outcome is therefore not obviously the product of filtering out both-sided repairs, but the BOTH rejections have not been coded for kind.

**Table 7.** Mining funnel per reason-coded round: decision rows (unique candidates in parentheses where they differ) and selected reason codes, counted in decision rows. "Other" combines refactoring, generated churn, new features, too large to establish, fix-cap drops and others. The first round of S1 (892 candidates, 15 accepted) logged no reason codes and is not included.

| Round (sample) | Decisions (candidates) | Accepted | Both changed to new behaviour | No parent mismatch | Not contract-related | Other |
|---|---|---|---|---|---|---|
| S1, second round | 1,259 | 21 | 109 | 161 | 375 | 593 |
| S2 | 853 | 26 | 27 | 431 | 69 | 300 |
| S3 | 490 | 21 | 13 | 83 | 227 | 146 |
| S4 | 994 (949) | 24 | 13 | 87 | 649 | 221 |
| S5 | 1,007 (947) | 42 | 22 | 227 | 444 | 272 |
| **Total** | **4,603 (4,498)** | **134** | **184** | **989** | **1,764** | **1,532** |

Two consequences follow. First, the study cannot estimate how often each direction occurs in practice: S5 reviewed 947 of its 12,832 pool candidates (7.4%), and the cue-ranked pools favour commits whose authors described them as contract fixes. Second, if some of the 184 BOTH rejections were in fact both-sided repairs of pre-existing mismatches, and if kind related to them differently, the binary outcome would describe only part of the phenomenon. Coding these rejections for kind and for a pre-existing mismatch would settle this; it is planned (Section 10.3). The single accepted BOTH item does not affect the GPT-kind tables (Section 4.4).

**Miner confidence** (post hoc). The miner was less confident about IMPL directions than about SPEC directions: confidence 2 (of 3) for 66 of 98 IMPL items (67%) against 58 of 124 SPEC items (47%). The association held in both confidence strata: 53/65 vs 5/56 at confidence 2 (OR 40.1 [13.7, 117.2]) and 65/80 vs 1/18 at confidence 3 (OR 49.3 [8.5, 285.7]). Uncertain direction keys therefore do not drive the result. A human audit of direction keys is not yet part of the pre-registered validation (Section 10.1).

**Contract style** (post hoc, descriptive). In code-first items (68 items with an annotation surface), the association was 34/41 vs 0/27; in design-first items (155 with a checked-in specification file), 84/104 vs 6/47. The association appears in both strata. All six accidental items repaired in the contract are design-first. Accidental divergences were proportionally more frequent in code-first items (27 of 68) than in design-first items (47 of 155).

### 7.6 Generalisation to new repositories (RQ3d)

S5 is the strongest single replication. Its 20 repositories were selected by metadata only, none had been used before, its frozen pool was new, review was round-robin with caps of 2 items per fix and 10 per repository, and the licence was checked at each parent commit. It yielded 61 items (SPEC 34, IMPL 27) from 42 fixes in 15 of the 20 repositories. The association held with both families at item and cluster level (Section 6.2, Section 7.4), and leaving out any single repository the largest item-level p was 8.7 × 10⁻⁶. The one process deviation, continuing the mining after a premature budget stop, was decided without seeing directions. Under the cue-free re-description S5 alone also passed (24/30 vs 0/10, Table 5).

**Answer to RQ3.** We found no measurement artefact that explains the association. It survived direction-blind re-description in two pooled tests that together cover every sample (S1 + S2; S3–S5), cue-free re-description in S3–S5 (where only S5 was large enough to pass alone), a second model family, the removal of server-error vocabulary, both miner-confidence strata and both contract styles, and it replicates on repositories selected mechanically. Three checks are still open: human labels ([[PENDING-HV]]), an open-weight model family ([[PENDING-OM]]) and memorisation probes ([[PENDING-CONTAM]]). The largest unresolved threats are that no human has yet coded kind, and selection: candidates that changed both sides to a new behaviour were rejected, and it is unknown how many of them were both-sided repairs of an existing mismatch.

---

## 8 RQ4: How Well Can the Repair Direction Be Triaged?

### 8.1 Phase I benchmarks: LLM versus codebook

We compared two triage methods on two pre-registered benchmarks.
- **Zero-shot LLM (LLM-abstain).** An LLM labeller reads the proposition and the package and answers SPEC, IMPL, BOTH, TEST or UNDECIDABLE.
- **Intent-evidence codebook.** An LLM labeller follows a written codebook that permits a SPEC or IMPL attribution only when independent intent evidence (a test, documentation, or history where available) supports it, using a search tool for such evidence, and otherwise answers UNDECIDABLE.

On a benchmark of injected faults (28 contract-side items and 11 code-side items), the zero-shot LLM reached macro-F1 0.94, the codebook 0.66–0.70 (two labellers) and the all-IMPL baseline 0.22. The codebook made few misattributions (2 of 28 contract-side items per labeller, within the pre-registered bound of 10%) but abstained on about half of them (15 and 13 of 28). On 18 real fixes from 11 repositories, the zero-shot LLM reached 0.86 and 0.88 (two labellers) against 0.72 and 0.70 for the codebook and 0.36 for the majority baseline. The pre-registered criterion that the codebook is *safer*, in the sense of decided accuracy at least equal to the LLM's mean (0.91), failed for one of the two codebook labellers (0.92 and 0.85). The codebook's extra abstentions cost coverage without buying accuracy. Both methods failed on the two items where a lenient contract met deliberately strict code (Section 6.1).

### 8.2 Using kind to correct the LLM (pre-registered)

**Hybrid override on S1 + S2.** If the LLM's errors were concentrated on accidental divergences, overriding them with "ACCIDENTAL → IMPL" would help. On the 85 SPEC/IMPL items of S1 and S2 (kinds DELIBERATE 61, ACCIDENTAL 24), the zero-shot LLM already labelled accidental divergences correctly (24/24 and 23/24 for two labellers), so the override changed one label. The pre-registered test was INSUFFICIENT (1 discordant item against a minimum of 5). Macro-F1 was 0.845 for the kind rule, 0.910 and 0.896 for the LLM, and 0.910 and 0.903 for the hybrid. The LLM's residual errors were almost all on deliberate divergences (47/61 correct for each labeller), mostly abstentions on items whose contract was later repaired (12 per labeller). A rule formed after seeing these data (use the kind rule only when the LLM abstains) reached macro-F1 0.976 for both labellers; it was exploratory and did not replicate (next paragraph).

**Fallback on S3.** The fallback rule was then pre-registered on S3 (40 items, 21 fixes, 8 repositories). Its primary test, that the kind rule is correct on the LLM's abstentions, was INSUFFICIENT: it was right on 6 of 6 abstention pairs, but these came from 3 items in one cluster, against a minimum of 8 pairs. Its key secondary test, that the fallback beats a forced-choice LLM (LLM-forced: the labeller must answer SPEC or IMPL), was NOT_BETTER: the forced-choice LLM won all 8 discordant pairs (reverse sign test p = 0.0039), although at the cluster level the difference rested on 2 of 21 clusters (p = 0.25). Macro-F1 was 0.766 for the kind rule, 0.575 and 0.639 for the abstaining LLM, 0.646 and 0.702 for the fallback, and 0.744 for both forced-choice labellers. The abstaining LLM's drop came from one repository that contributed 10 items from 2 fixes, 9 of them repaired in the contract; every LLM labeller called all 10 IMPL, while the kind rule was right on 9.

### 8.3 Kind rule versus forced-choice LLM on new samples (pre-registered)

On S4, the kind rule (GPT kinds), the abstaining LLM and the forced-choice LLM made identical predictions on all 36 items (macro-F1 0.917 each; with Claude kinds, the kind rule reached 0.944 at coverage 0.94). The pre-registered comparison had no discordant items and was INSUFFICIENT. On S5, the forced-choice LLM beat the kind rule: macro-F1 0.93 against 0.81 (0.86 with Claude kinds at coverage 0.95), with all 7 discordant items going to the LLM (two-sided exact McNemar p = 0.016). Pooled over S3–S5, macro-F1 was 0.88 for the forced-choice LLM, 0.83 for the kind rule (coverage 0.98) and 0.82 for the abstaining LLM (coverage 0.96).

**Multiplicity** (post hoc). Only two pre-registered triage comparisons had enough discordant items to be evaluated, and both favour the LLM. On S3, the pre-registered test that the fallback beats forced choice failed, and the reverse comparison, reported as a derived quantity, favoured forced choice (p = 0.0039). On S5, forced choice beat the kind rule (p = 0.016). Both p-values remain below their Holm thresholds over the two comparisons (0.0039 ≤ 0.025; 0.016 ≤ 0.05). The S3 result rests on two clusters.

**Table 8.** Macro-F1 of triage methods by sample. Two values = two labellers. Kind rule: DELIBERATE → SPEC, ACCIDENTAL → IMPL.

| Data | Kind rule | LLM-abstain | LLM-forced | Combination |
|---|---|---|---|---|
| Injected faults (Phase I) | — | 0.94 | — | codebook 0.66 / 0.70 |
| 18 real fixes (Phase I) | — | 0.86 / 0.88 | — | codebook 0.72 / 0.70 |
| S1 (rule only) | 0.820 (majority baseline 0.371) | — | — | — |
| S1 + S2 | 0.845 | 0.910 / 0.896 | — | hybrid 0.910 / 0.903 |
| S3 | 0.766 | 0.575 / 0.639 | 0.744 / 0.744 | fallback 0.646 / 0.702 |
| S4 | 0.917 | 0.917 | 0.917 | — |
| S5 | 0.81 | 0.90 | 0.93 | — |
| S3–S5 pooled | 0.83 | 0.82 | 0.88 | — |

**Answer to RQ4.** A zero-shot LLM with source access is a strong triage baseline, and an explicit intent-evidence codebook does not improve it. The accuracy of LLM triage on real fixes is unstable: the abstaining LLM ranged from macro-F1 0.575 to 0.917 across samples, and one repository with two large fixes was enough to move it by 0.3. The kind rule was more stable but not better: neither pre-registered attempt to combine it with the LLM beat the LLM alone, and pooled over the new samples the forced-choice LLM had the highest macro-F1. Kind explains why the LLM is right on accidental divergences and where it struggles on deliberate ones; it is not a better classifier.

---

## 9 Discussion

### 9.1 Implications for tool builders

**Do not assume the implementation is wrong.** In our confirmatory samples, more than half of the single-sided items (124 of 222) were repaired in the contract. A testing or repair tool that always proposes a code change would misroute those fixes. We do not claim that this proportion holds in general: the sampling is cue-ranked and excludes fixes that changed both sides (Section 7.5). We do claim that contract repair is common enough that a tool should treat it as a first-class outcome.

**Accidental-looking failures can usually be routed to code.** A runtime failure of the accidental kind is a strong signal of an implementation bug: 68 of 74 accidental divergences were fixed in the code. This includes the familiar case of unhandled exceptions and 5xx responses, which fuzzers already treat as bugs, but most accidental divergences in our corpus were not crashes. They were ignored parameters, missing mappings, wrong scopes and unset fields, which a fuzzer reports as schema violations or wrong status codes and which a status-code heuristic misses (Section 7.5).

**Deliberate-looking disagreements need a human decision, informed by the kind.** A clean, explicit rejection or response that contradicts the contract is more often a stale or under-specified contract, but about one deliberate divergence in five was still repaired in the code. Tools should surface the evidence for the kind (the guard, the explicit status, the declared route, with its location) next to any automatic verdict, so that the developer can check whether the code choice is still wanted. This is a design recommendation derived from our data, not an evaluated intervention: we have not tested whether showing the kind improves developers' decisions (Section 10.4).

**Discovery and triage are different problems.** For 45% of the S3–S5 items, a blind reader of the parent state did not describe the divergence the developer repaired, and for 39% it described a different one (Section 7.3). Many divergences are never fixed, and in a small post-hoc check the kind of an unrelated divergence showed no association with the fix that was made. Tools that discover divergences statically should not expect every finding to lead to a repair in either direction.

### 9.2 Implications for researchers

**Report LLM triage over many samples and clusters.** Our LLM labellers looked excellent on one sample and poor on the next, and in a post-hoc analysis the difference came from a single repository. A single-sample evaluation of LLM triage, ours included, can mislead by 0.3 in macro-F1. Evaluations should report results per repository and fix cluster and summarise them with cluster-aware statistics.

**Separate consistency, agreement and reliability.** Two sessions of one model agreed perfectly on several samples, and two model families agreed at κ 0.88–1.00. Neither is evidence that the construct is measured correctly. We recommend reporting intra-model consistency, inter-model agreement and human reliability as separate quantities, as Table 6 does.

**Control authoring leakage explicitly.** Whoever writes the item description in an LLM-coded study may know the outcome. A direction-blind writer, a matcher that keeps only descriptions of the same divergence, a mechanically enforced wording rule and a negative control on non-matching items together form a reusable design for this problem.

**Freeze and disclose.** Hash-freezing plans, packages and scorers before data existed let us retract a post-hoc claim (Section 7.2) and report negative triage results without ambiguity about what had been predicted.

### 9.3 When the kind rule fails

**Accidental divergences repaired in the contract.** The six cases come from four fixes in three samples, all with design-first contracts. Two items from one fix in S3 concern request patterns; three items from two fixes in S4 concern response bodies and a request location; one item in S5 concerns a request. In these cases the developer chose to document behaviour that, by the coders' reading, nobody wrote on purpose. A plausible reading is that the accidental behaviour had become relied upon, or that documenting it was cheaper than changing it; we did not test either explanation. These items are the most informative counter-examples for the theory and are listed in the replication archive.

**Deliberate divergences repaired in the code.** These 27 items come from 21 fixes and are concentrated in response semantics: status codes, response shapes and bodies, headers and parameters. In such cases the code was written on purpose, but the developer decided that the contract described the better behaviour. One plausible reading is that the intent changed between the time the code was written and the time the fix was made. Another is that the contract was the reference for clients, so that the cheaper repair was to restore conformance. We did not interview the developers, so we cannot distinguish these readings; a maintainer survey is future work.

### 9.4 Is the association trivially true?

Reviewers of an earlier version argued that "deliberate" may be a re-description of "the developer intended it, so they kept it". We take the concern seriously and make three observations.

First, the construct is judged *before* the fix, by readers who never see it. The empirical claim is therefore not that intended behaviour is kept, which would be close to a tautology, but that whether behaviour was written on purpose is recoverable from the parent state alone and that it predicts the later choice. The direction-blind re-descriptions (cue-free for S3–S5) show that this recovery does not depend on the miner's knowledge of the fix (Sections 7.2–7.3).

Second, the association is not deterministic. One deliberate divergence in five was repaired in the code, and six accidental divergences were repaired in the contract. A definitional relation would not produce these exceptions.

Third, the association is not explained by the most obvious observable cue. A rule based on server-error vocabulary performs at about chance on this corpus, and the association is at least as strong among items without such vocabulary (Section 7.5). In a small post-hoc negative control, the kind of a *different* divergence in the same package showed no association with the repair (Section 7.3).

What remains open is whether a *mechanical* operationalisation of kind, extracted from code features such as explicit throws, guards, annotation constraints or framework defaults, would reproduce the association without any reader. We have not built one.

### 9.5 Scope of the claim

The claim covers single-sided repairs of pre-existing contract–implementation mismatches in open-source Java, Kotlin and Go REST services, described and coded from static parent-state evidence. It does not cover commits that changed both sides, whether to new behaviour (184 rejected candidates, not coded) or to repair an existing mismatch; divergences observed only at runtime; other ecosystems, such as Python or TypeScript services; or closed-source services.

---

## 10 Threats to Validity

We follow the taxonomy of Wohlin et al. [Wohlin2012].

### 10.1 Construct validity

**Repair direction is not fault location.** The truth label is the developer's decision, not an objective judgement of which artifact was wrong. Some contract repairs may legitimise a bug. The Phase I real-fix benchmark contains two such candidates (Section 6.1), and we have not quantified the phenomenon.

**LLM labels without human ground truth (pending).** Every kind code, every proposition, every acceptance decision and every direction key was produced by an LLM. The human validation is pre-registered and frozen but not yet complete ([[PENDING-HV]]). Until it is, the evidence shows that LLMs from two families recover a consistent construct that predicts direction, not that this construct coincides with what developers or researchers mean by "deliberate". The human annotators read the miner's propositions, so the human study validates the coding step, not the authoring step. A human audit of direction keys and acceptance decisions is not part of the pre-registered validation.

**Authoring leakage.** The miner who wrote the primary propositions knew the direction, and its wording carries cues correlated with kind and with direction (Section 7.1). This threat is addressed by direction-blind re-descriptions in two pooled tests that together cover every sample, cue-free only for S3–S5 (Sections 7.2–7.3); per sample, only S5 was large enough to pass alone. The re-descriptions keep only SAME items (55% in S3–S5), and the package files themselves were selected by the direction-aware miner, which could carry a cue we have not controlled.

**UNCLEAR items.** Items whose two coders disagreed are excluded from the tables. There were 4 such items among the 223 with GPT kinds and 10 with Claude kinds. In a worst-case assignment (post hoc), every UNCLEAR item with SPEC truth was moved to the accidental arm and every one with IMPL truth to the deliberate arm. The association remained: 118/148 vs 6/74 (risk difference 0.716) with GPT kinds, and 118/144 vs 6/78 (0.743) with Claude kinds.

### 10.2 Internal validity

**Single model family in the cue-free re-description.** All roles in the S3–S5 re-description were Claude Sonnet sessions, because the GPT-family tool was unavailable. The original S3–S5 kinds came from GPT coders, and the two agreed at κ 0.850, but writer, matchers and coders of that study share one family.

**Hypothesis origin and forking paths.** The hypothesis came from post-hoc coding of the Phase I items, which are reported as exploratory only. All amendments and deviations are disclosed with their timing: two amendments to the first confirmatory plan before coding; a proposition-only control added after the primary result but frozen before it ran; a single further look in the first direction-blind study; a cluster-sensitivity addendum in S3, after mining and before any blind run; a mechanical scorer fix in S4 after the coder outputs were frozen and before any score was printed; and the continuation of S5's mining after a premature stop, decided without seeing directions. Some mining stages previewed candidates beyond their final review prefix, as documented in the mining reports; for S2, the preview covered 41 candidates beyond the prefix.

**Decisions taken by LLM agents.** The project used an LLM supervisor (Claude) that had access to the keys. Several methodological decisions were drafted by that supervisor under delegation from the human author: the single further look in the first direction-blind study, the S3 cluster addendum, the S5 mining continuation, and the plans of the cue-free re-description, the human validation and the open-model replication. Each was frozen before the data it governs were collected, and the decision log is part of the archive. The supervisor made no item-level judgement after opening the keys.

**Agentic coders.** Coders had shell access within their package directory. Some compared files across items within their batch, and some saw the *names* of the other coder's output files; none opened them. These incidents are disclosed per study and none exposed a direction.

**Contamination and memorisation (pending).** All repositories are public, and many fixes date from the period covered by the models' training data. A coder that had seen the post-fix version of a file could in principle recognise which side changed. Stripping messages, dates and SHAs does not prevent this. The popularity split in S1 (Section 6.2) is a weak check. A pre-registered memorisation probe study with the open-weight models (Section 7.4) tests direction recall without content, the gain from the repository identity, and recall of fix-commit subjects, and re-tests the association on fixes committed after the models' release ([[PENDING-CONTAM: contamination signal yes/no; H-C4 verdict on post-release items]]). Its results will not transfer to the proprietary coders, whose snapshots and cut-offs we did not record. Identifier obfuscation, which a reviewer also suggested, is not planned.

### 10.3 External validity

**Selection.** Candidate commits were selected by correction cues and reviewed by an LLM miner. 184 candidates that changed both artifacts to a new behaviour were rejected, against 134 accepted (Section 7.5). Their reasons mostly describe new behaviour, and whether any of them repaired a pre-existing mismatch was not established. If some did and kind relates differently to them, our results do not transfer to them. No human has audited the miner's acceptance and rejection decisions. The study cannot estimate prevalence: S5 reviewed 7.4% of its pool.

**Overlapping samples and clustering.** Re-descriptions and re-codings re-use items of S1–S5 and are not new evidence about the population. Items cluster within fixes (149 clusters for 223 items) and repositories (14 repositories at the cap of 10 items). The random-effects meta-analysis treats samples as independent, which they are in items but not in repositories: 13 of the 36 repositories appear in more than one of S1–S4 (three of them in three samples; none in S5). The cluster bootstrap resamples repositories within samples, so a repository that appears in two samples is treated as two independent clusters. The planned mixed model with random intercepts for repository and fix was degenerate because direction does not vary within fixes; the post-hoc penalised fix-level model with a repository intercept, which pools repositories across samples, agrees with the primary summary (Section 6.3).

**Ecosystems and contract styles.** The corpus covers open-source Java, Kotlin and Go services, about one third code-first and two thirds design-first. Python, TypeScript and C# services, and industrial services, are not represented.

**Static evidence only.** Upstream code was never executed. We do not know whether each divergence is observable at the API boundary, whether a fuzzer would report it, or what such a report would look like as input to triage. RQ1's pilot used different, injected faults. An end-to-end study that replays parent versions under a fuzzer is the most important extension for practical claims.

### 10.4 Conclusion validity

**Small accidental arms and zero cells.** Per-sample accidental arms had 11–19 items, and two samples had no accidental item repaired in the contract, so per-sample odds-ratio intervals are very wide. We therefore summarise with risk differences and cluster-bootstrap intervals, which are informative.

**Post-hoc summaries.** The meta-analysis, the cluster bootstrap, the trivial baseline, the vocabulary stratification, the selection analysis and the contract-style analysis were specified after the samples were scored. The confirmatory evidence consists of the pre-registered tests: the per-sample tests of S1, S3, S4 and S5, all of which passed, and the pooled direction-blind tests (S1 + S2, S3–S5), which passed. S2 has no pre-registered test of its own. The penalised fix-level model is also post hoc.

**One-sided tests and thresholds.** Kind tests were one-sided, which is defensible for the first confirmatory test and less so for later replications; all p-values for the kind association are small enough that two-sided tests lead to the same conclusions, and the interval estimates in Table 4 are two-sided. Minimum arm sizes varied between plans (Appendix A, Table A2).

**Triage metrics.** Macro-F1 counts abstentions as misses and favours forced choice by construction; we report coverage and decided accuracy alongside. Each labeller ran once, so run-to-run variance is unknown.

**Reproducibility of the instruments.** The proprietary models were accessed through agentic command-line tools; we recorded product names but no snapshot identifiers, temperature or seed. Re-running our scorers reproduces our numbers from the frozen codes; it does not regenerate the codes. The open-weight replication will provide a re-runnable instrument.

---

## 11 Conclusion

When a REST API and its contract disagree, the side developers repair is strongly associated with what kind of divergence it is. Across five disjoint samples mined after the hypothesis was frozen, 223 items from 149 fixes in 36 repositories, deliberate divergences were repaired in the contract with probability about 0.81 and accidental ones with probability about 0.08 (random-effects OR 40.3 [14.9, 109.4], I² = 0%; cluster-bootstrap risk difference 0.73 [0.62, 0.83]). The association passed every pre-registered per-sample test, replicated on repositories selected mechanically and never used before, held with a second model family and with direction-blind descriptions in pooled tests covering every sample (cue-free for the last three), agreed with a penalised fix-level model, and was not explained by server-error vocabulary, miner confidence or contract style. It is asymmetric: accidental divergences are almost always repaired in the code; deliberate ones usually, but not always, lead to a contract change.

As a triage method, kind does not beat a forced-choice LLM, and LLM triage accuracy varies widely between samples. Kind is therefore best read as an *explanation* of repair direction and as a check on automated triage, not as a replacement for it. Testing and repair tools should treat contract repair as a first-class outcome and surface the evidence for the divergence kind.

Three pre-registered studies will complete the evidence: a human validation of the kind codes ([[PENDING-HV]]), an open-weight model replication ([[PENDING-OM]]) and memorisation probes ([[PENDING-CONTAM]]). Beyond them, the most valuable extensions are an end-to-end study that starts from fuzzer reports on replayed parent versions, a mechanical operationalisation of kind, a kind coding of the candidates that changed both sides, a corpus from other ecosystems, and a study of whether showing the kind helps developers decide.

---

## 12 Declarations

**Data availability.** An anonymised replication archive accompanies this submission ([[ARCHIVE-DOI: to be deposited before submission]]). It contains the plans and their freeze manifests, the task texts, the scorers and their tests, the mining scripts and review-decision logs, the keys, all blind codes and labels, the re-analysis scripts (`build_dataset.py`, `reanalysis.py`, `leakage_check.py`, `selection.py`) and their outputs, and the human-validation, open-model and memorisation-probe kits, and the mixed-model scripts (`glmm.R`, `glmm_blme.R`) with their outputs. A reproduction script re-runs the frozen scorers of the confirmatory studies and reproduces their committed outputs byte for byte; a second script checks every file hash in the freeze manifests. The pilot and Phase I benchmarks have their own scripts. **Upstream excerpts are licence-gated:** item packages contain excerpts of upstream code under the licence in force at each item's parent commit. All but two are under open-source licences (Apache-2.0, MIT, EPL-2.0, MPL-2.0, GPL-3.0, AGPL-3.0); two items (one in S2, one in S3) are under CC BY-NC 4.0, which is not an open-source licence, and are released for non-commercial research only. The excerpts are checked at each parent commit and are distributed only through the archive with per-directory licence texts, not in the article or the public repository. Transcripts that echo upstream patches or credentials found in upstream code are withheld.

**Overlap with other work.** Two companion studies by the same authors, under review, examine REST behaviour changes without contract changes and access-control vulnerabilities. They use different research questions and different items; none of the 248 items of this article is analysed there. This article extends an unpublished conference-style manuscript of the same study.

**Disclosure of AI use.** LLMs are measurement instruments in this study: GPT-family coders and labellers (Codex, gpt-6.1-sol) and Claude-family coders, writers and matchers (Claude Sonnet). Their roles, prompts and outputs are part of the method (Section 4) and of the archive. An LLM supervisor (Claude) drafted several plans under delegation from the human author, as listed in Section 10.2. LLM assistants (Claude and Codex) were used to write mining, packaging and scoring scripts, for independent numeric and claim reviews, and to draft and edit the text. The authors reviewed all generated content and take responsibility for it.

**Funding, ethics, conflicts of interest.** [[AUTHORS: funding statement; ethics statement for the human-validation annotators; competing interests]]

---

## References

*Keys `P…` and `arXiv…` are entries of the existing bibliography. New entries are listed with DOIs in `NEW_REFERENCES.md`.*

- [Aghajani2019] Aghajani E, Nagy C, Vega-Márquez OL, Linares-Vásquez M, Moreno L, Bavota G, Lanza M (2019) Software documentation issues unveiled. ICSE 2019. doi:10.1109/ICSE.2019.00122
- [Ahmed2025] Ahmed T, Devanbu P, Treude C, Pradel M (2025) Can LLMs replace manual annotation of software engineering artifacts? MSR 2025. doi:10.1109/MSR66628.2025.00086
- [Anvik2006] Anvik J, Hiew L, Murphy GC (2006) Who should fix this bug? ICSE 2006. doi:10.1145/1134285.1134336
- [Arcuri2019] Arcuri A (2019) RESTful API automated test case generation with EvoMaster. ACM TOSEM. doi:10.1145/3293455
- [Baltes2026] Baltes S, Angermeir F, Arora C, et al. (2026) Guidelines for empirical studies in software engineering involving large language models. Empirical Software Engineering 32(2). doi:10.1007/s10664-026-10922-3
- [Barr2015] Barr ET, Harman M, McMinn P, Shahbaz M, Yoo S (2015) The oracle problem in software testing: a survey. IEEE TSE 41(5). doi:10.1109/TSE.2014.2372785
- [Corradini2022] Corradini D, Zampieri A, Pasqua M, Viglianisi E, Dallago M, Ceccato M (2022) Automated black-box testing of nominal and error scenarios in RESTful APIs. STVR 32(5). doi:10.1002/stvr.1808
- [Daniel2009] Daniel B, Jagannath V, Dig D, Marinov D (2009) ReAssert: suggesting repairs for broken unit tests. ASE 2009. doi:10.1109/ASE.2009.17
- [DerSimonian1986] DerSimonian R, Laird N (1986) Meta-analysis in clinical trials. Controlled Clinical Trials 7(3):177–188. doi:10.1016/0197-2456(86)90046-2
- [DiLauro2021] Di Lauro F, Serbout S, Pautasso C (2021) Towards large-scale empirical assessment of web APIs evolution. ICWE 2021. doi:10.1007/978-3-030-74296-6_10
- [EdDouibi2017] Ed-douibi H, Cánovas Izquierdo JL, Cabot J (2017) Example-driven web API specification discovery. ECMFA 2017. doi:10.1007/978-3-319-61482-3_16
- [Ernst2023] Ernst NA, Baldassarre MT (2023) Registered reports in software engineering. Empirical Software Engineering 28(2). doi:10.1007/s10664-022-10277-5
- [Gilardi2023] Gilardi F, Alizadeh M, Kubli M (2023) ChatGPT outperforms crowd workers for text-annotation tasks. PNAS 120(30). doi:10.1073/pnas.2305016120
- [Golchin2024] Golchin S, Surdeanu M (2024) Time travel in LLMs: tracing data contamination in large language models. ICLR 2024. https://arxiv.org/abs/2308.08493
- [Hao2013] Hao D, Lan T, Zhang H, Guo C, Zhang L (2013) Is this a bug or an obsolete test? ECOOP 2013. doi:10.1007/978-3-642-39038-8_25
- [HatfieldDodds2022] Hatfield-Dodds Z, Dygalo D (2022) Deriving semantics-aware fuzzers from web API schemas. ICSE-Companion 2022. doi:10.1145/3510454.3528637
- [Herzig2013] Herzig K, Just S, Zeller A (2013) It's not a bug, it's a feature: how misclassification impacts bug prediction. ICSE 2013. doi:10.1109/ICSE.2013.6606585
- [Higgins2002] Higgins JPT, Thompson SG (2002) Quantifying heterogeneity in a meta-analysis. Statistics in Medicine 21(11):1539–1558. doi:10.1002/sim.1186
- [Kapoor2023] Kapoor S, Narayanan A (2023) Leakage and the reproducibility crisis in machine-learning-based science. Patterns 4(9). doi:10.1016/j.patter.2023.100804
- [Kim2024] Kim M, Stennett T, Shah D, Sinha S, Orso A (2024) Leveraging large language models to improve REST API testing. ICSE-NIER 2024. doi:10.1145/3639476.3639769
- [Lamothe2021] Lamothe M, Guéhéneuc YG, Shang W (2021) A systematic review of API evolution literature. ACM Computing Surveys 54(8). doi:10.1145/3470133
- [MartinLopez2021] Martin-Lopez A, Segura S, Ruiz-Cortés A (2021) RESTest: automated black-box testing of RESTful web APIs. ISSTA 2021. doi:10.1145/3460319.3469082
- [Panthaplackel2021] Panthaplackel S, Li JJ, Gligoric M, Mooney RJ (2021) Deep just-in-time inconsistency detection between comments and source code. AAAI 2021. doi:10.1609/aaai.v35i1.16119
- [Sainz2023] Sainz O, Campos J, García-Ferrero I, Etxaniz J, Lopez de Lacalle O, Agirre E (2023) NLP evaluation in trouble: on the need to measure LLM data contamination for each benchmark. Findings of EMNLP 2023. doi:10.18653/v1/2023.findings-emnlp.722
- [Sallou2024] Sallou J, Durieux T, Panichella A (2024) Breaking the silence: the threats of using LLMs in software engineering. ICSE-NIER 2024. doi:10.1145/3639476.3639764
- [Tan2012] Tan SH, Marinov D, Tan L, Leavens GT (2012) @tComment: testing Javadoc comments to detect comment-code inconsistencies. ICST 2012. doi:10.1109/ICST.2012.106
- [Wen2019] Wen F, Nagy C, Bavota G, Lanza M (2019) A large-scale empirical study on code-comment inconsistencies. ICPC 2019. doi:10.1109/ICPC.2019.00019
- [Wohlin2012] Wohlin C, Runeson P, Höst M, Ohlsson MC, Regnell B, Wesslén A (2012) Experimentation in software engineering. Springer. doi:10.1007/978-3-642-29044-2
- [Zheng2023] Zheng L, Chiang WL, Sheng Y, et al. (2023) Judging LLM-as-a-judge with MT-Bench and Chatbot Arena. NeurIPS 2023 Datasets and Benchmarks. https://arxiv.org/abs/2306.05685
- [Zhou2017] Zhou Y, Gu R, Chen T, Huang Z, Panichella S, Gall H (2017) Analyzing APIs documentation and code to detect directive defects. ICSE 2017. doi:10.1109/ICSE.2017.11
- Existing keys reused: [P001], [P002], [P003], [P004], [P006], [P015], [P018], [P019], [P032], [arXiv2512_08706], [arXiv2607_12101], [arXiv2609_27806] (see `10_paper/references.bib`).

---

## Appendix A: Study Inventory

**Table A1.** Mapping from the study names used in this article to internal identifiers. Mining tasks (T…) produced items; experiments (E…) coded and scored them. Item-id prefixes: X = S1, W = S2, V = S3, U = S4, Q = S5.

| Phase | Article name | Internal id(s) | Items / data | Role in the article | Status |
|---|---|---|---|---|---|
| I | Fuzzing pilot | E1 (+ E2 baseline labelling) | 4 SUTs; spec mutants; 161 baseline violations | RQ1 | descriptive |
| I | Code-mutant study and codebook evaluation | E5 (v1–v3) | 12 code mutants; codebook v0.5–v0.6 | RQ1, RQ4 | pre-registered (v2, v3) |
| I | Triage benchmark, injected faults | E4 (+ E5 v3 primary items) | 28 SPEC items (E4) + 11 IMPL items (E5 v3); 22 decoys | RQ4 | pre-registered |
| I | Triage benchmark, real fixes | E6 (mining T42–T44) | 18 items, 11 repos (subset of 25 mined) | RQ4 | pre-registered |
| I | Hypothesis-forming coding | E7 exploratory set | 25 items | RQ2 origin | exploratory |
| II | S1 | E7 (mining T45, T46) | 45 items, 15 repos | RQ2 | pre-registered |
| II | S2 | T47 items; coded in E8b (blind) and E9 (miner text) | 41 items, 8 repos | RQ2, RQ3a | pre-registered |
| II | Direction-blind re-description I | E8, E8b (amendment B1) | S1 + S2 | RQ3a | pre-registered |
| II | Hybrid override | E9 Part B (Part A: Phase I items) | S1 + S2, 85 items | RQ4 | pre-registered |
| II | S3 and fallback triage | E10 (mining T48), E10 addendum | 40 items, 8 repos | RQ2, RQ4 | pre-registered |
| II | Cross-family re-coding | E11 | S1–S3, 125 items | RQ3b | pre-registered |
| II | S4 | E12 (mining T49) | 36 items, 6 repos | RQ2, RQ3b, RQ4 | pre-registered |
| III | S5 | E13 (mining T50, T50b; repository selection by metadata) | 61 items, 15 of 20 repos | RQ2, RQ3d, RQ4 | pre-registered |
| III | Cue-free direction-blind re-description II (H-blind-1/2 = H-E14-1/2) | E14 | S3–S5, 137 items | RQ3a | pre-registered |
| III | Re-analysis, leakage check, selection, descriptives | journal analysis (`reanalysis.py`, `leakage_check.py`, `selection.py`, `describe_items.py`) | 223 items | RQ2, RQ3c | post hoc |
| III | Contract-specificity exploration | X_specificity | S3–S5 | RQ2 (secondary) | post hoc |
| III | Human validation | HV | 120 + 10 calibration items | RQ3b | pre-registered, **pending** |
| III | Open-weight replication | OM (deviation D1: 14B/8B models) | 222 items | RQ3b | pre-registered, **pending** |
| III | Memorisation probes | CONTAM | 222 items | RQ3b, contamination | pre-registered, **pending** |
| III | Mixed-effects models | `glmm.R` (planned; degenerate), `glmm_blme.R` (penalised, fix level) | 219 items / 147 fixes (GPT kinds) | RQ2 | prepared before run; penalised model post hoc |

**Table A2.** Pre-registered minimum sizes for the kind × direction tests.

| Study | Minimum per arm | Verdict |
|---|---|---|
| S1 | 8 | PASS |
| Direction-blind re-description I (S1 alone / S1 + S2) | 8 | INSUFFICIENT / PASS |
| S2 alone | — | no pre-registered test (descriptive) |
| S3 | 8 | PASS |
| Cross-family re-coding (S1–S3) | 5 | PASS |
| S4 (GPT and Claude coders) | 5 | PASS, PASS |
| S5 (GPT and Claude coders) | 5 | PASS, PASS |
| Cue-free re-description II (S3–S5) | 8 | PASS (S3, S4 alone: INSUFFICIENT) |
| Human validation | 10 | [[PENDING-HV]] |
| Open-weight replication | 10 | [[PENDING-OM]] |

**Table A3.** Pre-registered triage tests.

| Test | Data | Minimum | Result | Verdict |
|---|---|---|---|---|
| Codebook safer than LLM (decided accuracy) | 18 real fixes | — | 0.92 / 0.85 vs 0.91 | FAIL |
| Hybrid override beats LLM | S1 + S2 | 5 discordant | 1 discordant (1 win) | INSUFFICIENT |
| Kind rule right on LLM abstentions | S3 | 8 pairs | 6/6 pairs, 3 items, 1 cluster | INSUFFICIENT |
| Fallback beats forced choice | S3 | 5 discordant | 0 wins, 8 losses | NOT_BETTER |
| Kind rule vs forced choice | S4 | 5 discordant | 0 discordant | INSUFFICIENT |
| Kind rule vs forced choice | S5 | 5 discordant | 0 vs 7; McNemar p = 0.016 | favours LLM |
