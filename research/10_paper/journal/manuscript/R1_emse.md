# Spec or Bug? Divergence Kind and the Side Developers Repair When a REST API and Its Contract Disagree

[[AUTHORS]]

*Manuscript prepared for Empirical Software Engineering (Springer). Markdown source; to be converted to svjour3. Placeholders of the form `[[PENDING-…]]` mark results of pre-registered studies that are still running; they will be filled from the frozen scorers' outputs and must not be read as results.*

---

## Abstract

**Context.** When a REST implementation and its OpenAPI contract disagree, a failing test does not say which artifact is wrong.

**Objective.** We ask which side developers repair, and whether the *kind* of the divergence, judged before the fix, explains that choice.

**Method.** We mined 223 divergence items from 149 real contract-alignment fixes in 36 public Java, Kotlin and Go services, in five disjoint samples mined after the hypothesis was frozen. Blind LLM coders saw only the parent state and classified each divergence as *deliberate* (behaviour produced by code written for it) or *accidental* (a side effect of an omission). Plans and scorers were hash-frozen. Robustness studies re-described items blind to the direction, re-coded them with a second model family, checked the keys against the fix diffs, and compared kind with simpler predictors.

**Results.** Deliberate divergences were repaired in the contract in 118 of 145 cases, accidental ones in 6 of 74: a risk difference of 0.73 (95% CI 0.61–0.84, repository bootstrap). Every pre-registered per-sample test passed, and the association held with direction-blind, cue-free descriptions, within divergence types, and in a sixth, TypeScript and Python sample. That accidental divergences are fixed in the code is nearly expected by construction; in the informative deliberate arm, contract repair ranged from about half of status-code and parameter divergences to all route, enumeration, scope and required-flag divergences. Kind added no measurable information beyond a forced-choice LLM's direction guess and, as a triage rule, did not beat it. Human validation is pending ([[PENDING-HV: human–human κ; association with human kinds]]).

**Conclusion.** Divergence kind is an interpretable account of which side developers repair, and of what an LLM's direction guess tracks; it is not a better predictor than the LLM. Tools should not assume that the implementation is wrong, and should show the evidence for the kind.

**Keywords:** REST APIs · OpenAPI · specification–implementation inconsistency · test oracle · repair direction · LLM-based annotation · pre-registration

---

## 1 Introduction

Schema-based REST testing tools use the OpenAPI document twice: to generate requests and to judge responses. EvoMaster [Arcuri2019, Arcuri2021], Schemathesis [HatfieldDodds2022], RESTest [MartinLopez2021] and RestTestGen [Corradini2022] report a failure when a response violates the contract, while RESTler [P006] reports server errors on stateful request sequences. Such reports are common. In fifteen days of online testing of 13 industrial APIs, 63% of failures, and half of the 147 faults analysed in 11 of these APIs, were disconformities between specification and response [P001]; a side analysis that ran Schemathesis on over 1,000 public specifications reported some mismatch in almost 99% of them [P004]. Each of these reports has at least two possible origins: the implementation is faulty, or the specification is wrong, incomplete or stale. The tools we reviewed report the violation; none of them says which side to repair. Martin-Lopez et al. name automated fault identification, grouping failures into unique faults, as the first open challenge of online testing [P001].

A pilot with injected faults in four open-source services (Appendix B) illustrates the problem: code faults surfaced reliably under fuzzing, contract faults only for some fault classes, and 26 of 161 violations on the unmodified services came from the test harness. In the pilot's labelling, which was partly LLM-adjudicated and is therefore only indicative, 30 of 112 decidable violations needed changes to both sides. We set those aside and study divergences that developers resolved by changing one side.

This question is a concrete instance of the test oracle problem [Barr2015]. A contract is an oracle that can itself be wrong, and the decision about which artifact to change falls to the developer. The decision matters in practice. If a tool, or an LLM-based repair agent, assumes that the implementation is wrong, it will propose code changes that break clients who depend on deliberate behaviour. If it assumes that the contract is wrong, it may legitimise a bug by documenting it.

We call the question *repair-direction triage*: given a divergence between a contract and an implementation, which artifact will the developer change? We study it empirically on real fixes, and we ask whether a property of the divergence that can be judged *before* the fix, from the parent state alone, explains the answer. The property is the divergence *kind*. A divergence is **deliberate** if the implementation behaviour comes from code explicitly written to produce it, such as a guard, an explicit status code or a declared route. It is **accidental** if the behaviour is a side effect of an omission, such as an unhandled exception or a missing branch.

### 1.1 Why this needs a careful design

The obvious way to study this question is also the most fragile. Repair directions come from version history, divergences must be described in words, and kinds must be judged by someone. In our study all three steps were carried out by large language models (LLMs) acting as blind, role-separated instruments. This raises three risks. First, whoever describes the divergence may know the fix and leak the direction in the wording. Second, part of the expected association is close to definitional: an oversight is usually fixed in the code, so the accidental arm is expected almost by construction, and the informative content lies in the deliberate arm, in whether kind can be judged blind from the parent state, and in the exceptions. Third, LLM coders may agree with one another for reasons unrelated to the construct, and kind may merely restate what an LLM would guess about the direction anyway. We therefore organise the study in three phases (exploratory, confirmatory, robustness and generalisation), pre-register every confirmatory test, re-describe items without knowledge of the direction and without causal vocabulary, and test post hoc what kind adds to simpler predictors.

### 1.2 Research questions

- **RQ1 (Kind and direction; confirmatory).** Does the kind of a divergence, judged blind from the parent state, predict which side the developer repairs? How large is the association across independent samples, once clustering by repository and fix is taken into account?
- **RQ2 (Robustness).** Is the association an artefact of the measurement?
  - **RQ2a (Leakage).** Does it survive descriptions written by a reader who does not know the direction and may not use causal or omission vocabulary?
  - **RQ2b (Instrument).** Does it depend on the coders' model family, and how does LLM coding compare with human coding?
  - **RQ2c (Trivial cues, keys and selection).** Is it explained by mechanically observable error vocabulary, by the miner's confidence or errors in its direction keys, by the miner's choice of package files, by the contract style, or by the exclusion of commits that changed both sides?
  - **RQ2d (Generalisation).** Does it hold on repositories selected mechanically and never used before?
  - **RQ2e (Incremental validity; post hoc).** Does kind carry information beyond the type of divergence and beyond an LLM's own guess of the direction?
- **RQ3 (Triage).** How accurately do a zero-shot LLM, an intent-evidence codebook, the kind rule, and combinations of them predict the repaired side, and how stable is that accuracy across samples?

RQ1 and RQ2 carry the main claim. RQ3 tests the obvious practical use of the finding and reports a mostly negative result.

### 1.3 Contributions

1. **A labelled corpus of repair directions.** 248 divergence items from 174 real contract-alignment fixes in 40 repositories, each with the developer's repair direction and a licence-checked excerpt package of the parent state. The 223 confirmatory items form five disjoint samples.
2. **A blind coding instrument for divergence kind**, with intra-model consistency, inter-model agreement and (pending) human reliability reported separately.
3. **Confirmatory and robustness evidence for the kind → direction association.** It replicates in five disjoint samples, at the level of fix clusters where this was tested, with two model families, on repositories never used before, with direction-blind descriptions in two pooled tests that together cover every sample (cue-free for S3–S5), within items that carry no server-error vocabulary, and within divergence types. The LLM-mined direction keys never contradict the developers' diffs where the diff decides.
4. **A negative triage result and a bound on what kind adds.** On real fixes, the accuracy of LLM triage varies strongly between samples; neither a kind-based rule nor any pre-registered combination with it beats a forced-choice LLM, and kind adds no measurable information beyond that LLM's guess. Kind is best read as an interpretable account of what the guess tracks.
5. **A pre-registered, hash-frozen protocol for LLM-coded empirical studies**, with every amendment and deviation disclosed with its timing, a reason-coded selection funnel for every mining round that logged reason codes (all except the first round of S1), and a replication archive whose frozen scorers reproduce their outputs byte for byte.

### 1.4 Structure

Section 2 gives background and a running example, Section 3 related work and Section 4 the design. Sections 5–7 answer RQ1–RQ3, Section 8 discusses the results, Section 9 covers threats to validity and Section 10 concludes. Appendices A–D give the study inventory, the fuzzing pilot, a secondary specificity analysis and the mining funnel.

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

Kind is judged from the parent state, before the fix. Whether the developer later keeps *Y* is not visible to the coder. Whether the developer intended *Y* is known only after the fact (Section 8.4).

### 2.3 Running example

Two items from the first confirmatory sample illustrate the setting. Both propositions were written by the miner in the neutral template; identifiers are shortened.

- **A deliberate divergence repaired in the contract.** In a water-management data service (`cwms-data-api`), the proposition reads: *GET …/profile-instance/…: contract says `start` and `end` are optional with default years 1800 and 3000; implementation does require both query parameters before retrieving the profile instance.* The requirement comes from an explicit check in the handler, so both blind coders coded it DELIBERATE. The developer made both parameters required in the contract (SPEC).
- **An accidental divergence repaired in the code.** In an asset-administration-shell server (`basyx-java-server-sdk`), the proposition reads: *GET /lookup/shells: contract says `assetIds` is optional; implementation does call stream on the nullable `assetIds` argument.* A request without the parameter fails with an exception that no code was written to produce. Both coders coded it ACCIDENTAL. The developer added the missing null handling (IMPL).

A schema-based fuzzer would flag both operations, in the first case as a valid request rejected and in the second as a server error. Only the first was resolved by changing the contract.

---

## 3 Related Work

### 3.1 The contract as test oracle in REST API testing

Black-box and white-box REST fuzzers use the OpenAPI document as both input model and oracle. RESTler infers producer–consumer dependencies and fuzzes stateful sequences [P006]. EvoMaster generates system tests with evolutionary search, originally in white-box mode [Arcuri2019] and later also black-box [Arcuri2021]. Schemathesis derives property-based tests from the schema and checks responses against it [HatfieldDodds2022]. RESTest supports constraint-aware black-box testing, including inter-parameter dependencies [MartinLopez2021]. RestTestGen tests nominal and error scenarios [Corradini2022]. Surveys and tool comparisons describe this landscape and its open problems [P002, P003, P004]; LLM-assisted approaches enrich specifications with constraints and examples drawn from their natural-language descriptions [Kim2024], and LLM-based testers generate inputs and request sequences with small fine-tuned models [Kim2025LlamaRestTest] or cooperating agents [Kim2025AutoRestTest].

The usual oracles are 5xx responses, an implicit oracle in the sense of Barr et al. [Barr2015], and schema violations, a specified oracle derived from the OpenAPI document. Neither needs an expected output, and the second presupposes that the contract is right. Several studies show that the presupposition often fails. Martin-Lopez et al. found that disconformities between specification and response dominated the failures of online testing [P001]; Kim et al. list mismatches between services and their specifications as a cause of low coverage, and report some mismatch in almost 99% of over 1,000 public specifications checked with Schemathesis [P004]; and Zhang and Arcuri name faulty or under-specified schemas as a main obstacle to fuzzer coverage [P003]. Mazhar et al. inject faults into OpenAPI documents to measure their effect on black-box testing effectiveness, holding the implementation fixed [arXiv2607_12101]. None of these studies attributes a reported failure to one side or predicts which side a developer will change.

### 3.2 Specification inference, contract quality and repair

A second line of work improves the contract. Respector generates REST specifications by static analysis; against developer-written specifications of 15 APIs it found 228 endpoint methods, 2,795 parameters and 502 responses missing, and 4 inconsistent constraints that developers confirmed [P018]. RestPi infers path-sensitive types for REST APIs [P019]. DualMine combines static and dynamic evidence to discover constraints, validating each against the other [arXiv2609_27806]. Example-driven discovery infers specifications from API call examples [EdDouibi2017], and LLM-based generators derive them from source code [Deng2025LRASGen]. Work on wrapping REST APIs for LLM agents repairs documentation-detectable defects such as authentication, base URLs and undocumented headers [P032]. These approaches share an assumption: the contract is the artifact to be improved. Our data show that this assumption is right for most deliberate divergences and wrong for almost all accidental ones.

API evolution research explains why developers might prefer contract edits. Changing observable behaviour can break clients; a systematic review documents the breadth of this literature [Lamothe2021], and studies of OpenAPI descriptions mined from public repositories show that most are committed once, while the rest change in bursts [DiLauro2021, DiLauro2022]. Two companion studies by the same authors use different items and research questions (Section 11).

### 3.3 Which artifact is wrong? Inconsistency resolution in other artifact pairs

The question "when two artifacts disagree, which one is wrong?" has been studied for several artifact pairs outside REST. For **tests and code**, Hao et al. classify whether a failing test reveals a product bug or is simply obsolete [Hao2013], and test-repair tools such as ReAssert propose changes to the test rather than the code [Daniel2009]. For **comments and code**, @tComment detects inconsistencies between Javadoc null and exception comments and method behaviour but leaves the side to the developer; of five inconsistencies that developers confirmed, one was fixed in the code and four in the comment [Tan2012]; Wen et al. study code–comment inconsistencies at scale [Wen2019]; just-in-time detectors flag comments made stale by a code change [Panthaplackel2021]; and an LLM-based approach detects inconsistencies and rectifies them by rewriting the comment, which implicitly chooses a side [Rong2025]. For **API documentation and code**, Zhou et al. detect directive defects, such as undocumented parameter constraints, by analysing both [Zhou2017], and Aghajani et al. catalogue documentation issues discussed by developers in mailing lists, Stack Overflow, issue trackers and pull requests [Aghajani2019]. For **issue reports**, Herzig et al. showed that many reports filed as bugs are not bugs, which distorts downstream analyses [Herzig2013]; bug-triage research more generally assigns reports to developers [Anvik2006].

Our study borrows the question but differs in three ways: the pair is a machine-readable contract and its implementation, either of which can be the reference; the outcome is the developer's own repair choice on real fixes; and the predictor is judged from the parent state alone, before the fix.

### 3.4 Failure diagnosis and triage in REST testing

RBCTest mines constraints on response bodies from OpenAPI descriptions with an LLM and reported 46 mismatches between specification and responses in 19 APIs [Huynh2025RBCTest]; like the fuzzers, it reports a mismatch without attributing it to a side. The authors of RESTifAI classify failing tests with domain experts as Bug, Enhancement or Invalid [arXiv2512_08706], following LogiAgent [Zhang2025LogiAgent]; many "Invalid" cases stem from business rules not captured in the contract, which shows that the distinction matters and is still made by hand. We found no REST testing tool that attributes a reported failure to the contract or to the implementation; that decision is left to a human, and it is the one we study.

### 3.5 LLMs as annotators and measurement instruments

LLMs are increasingly used to annotate research data. In social science, Gilardi et al. reported that ChatGPT outperformed crowd workers on several text-annotation tasks [Gilardi2023]. In software engineering, Ahmed et al. asked whether LLMs can replace manual annotation of SE artifacts and found that model–model agreement indicates whether a task is suitable for LLM annotation and model confidence which samples can be delegated, while warning that some tasks still need human annotators [Ahmed2025]. Across 20 NLP evaluation tasks, agreement between LLM judges and humans varied by task, so LLM labels need validation against task-specific human labels [Bavaresco2025]. Research on LLM-as-a-judge documents position, verbosity and self-enhancement biases [Zheng2023]. Sallou et al. discuss threats specific to using LLMs in SE research, including closed models, non-determinism and data leakage [Sallou2024], and recent guidelines for empirical SE studies involving LLMs call for reporting model versions, prompts, and human validation of LLM-produced labels [Baltes2026]. Our design follows these recommendations where it can (role separation, blinding, hash-frozen prompts, two model families, pre-registered human validation), and reports intra-model consistency, inter-model agreement and human reliability separately.

### 3.6 Leakage and contamination in evaluation

Data leakage, where information about the outcome enters the predictors, is a recognised cause of irreproducible results in machine-learning-based science [Kapoor2023]. In our setting the main channel is *authoring leakage*: the miner who writes a divergence description knows how it was fixed. A second channel is *contamination*: models may have seen the repositories, and even the fixes, during training. Golchin and Surdeanu propose methods to detect such contamination [Golchin2024], and Sainz et al. argue that contamination should be measured per benchmark [Sainz2023]. We address authoring leakage directly (Sections 6.1–6.3) and contamination only partly (Sections 6.4, 9.2): open-weight models showed no recall of the fixes, and GPT kinds held on later fixes.

### 3.7 Pre-registration in software engineering

Pre-registration separates hypothesis-testing from hypothesis-generating research and is now offered as registered reports by several SE venues [Ernst2023]. We pre-registered every confirmatory test, froze plans and scorers by SHA-256 hash before the data they evaluate existed, and report every amendment with its timing.

### 3.8 Gap

We found no work that (1) predicts which artifact a developer will repair when a REST contract and its implementation disagree, (2) evaluates such a prediction against real developer fixes, or (3) identifies a property of the divergence, judged before the fix, that explains the repair direction. This article addresses all three, and evaluates how robust the answer is to the way it was measured.

---

## 4 Study Design

### 4.1 Overview: three phases

The study grew in stages, and we report it as three phases with different evidential status (Figure 1). Appendix A maps every study to its internal experiment identifier and frozen files.

- **Phase I: exploration (not confirmatory).** A fuzzing pilot on four systems under test (SUTs) with injected contract and code faults (Appendix B); two pre-registered triage benchmarks, one with injected faults and one with 18 real fixes (RQ3); and post-hoc coding of the first 25 real-fix items, from which the kind hypothesis was formed. Nothing from Phase I enters the confirmatory tables.
- **Phase II: confirmation (pre-registered).** Four disjoint samples of real contract-alignment fixes, S1–S4, mined after the hypothesis was frozen (RQ1). S1, S3 and S4 have their own pre-registered kind × direction test; S2 extends S1's frozen pool, and its pre-registered test is the direction-blind test pooled with S1 (Section 6.2). Triage tests (RQ3), a direction-blind re-description of S1 and S2, and a re-coding of S1–S3 by a second model family also ran in this phase.
- **Phase III: robustness and generalisation.** S5, the fifth disjoint sample with its own pre-registered test, comes from 20 repositories selected mechanically and never used before; S6 extends the design to TypeScript and Python services (RQ2d). A second pre-registered direction-blind re-description, with a stricter cue-free wording rule, covers S3–S5 (RQ2a). Post-hoc analyses, labelled as such, pool all disjoint data, test simpler baselines, check the direction keys against the fix diffs and report the selection funnel (RQ1, RQ2c, RQ2e). An open-weight replication and a contamination study are complete; a human validation is in progress (RQ2b).

**Figure 1 (specification).** Study overview, one box per phase with sample sizes; to be redrawn as a vector figure.

```text
PHASE I   Exploration    pilot (4 SUTs) · triage benchmarks (injected faults; 18 real fixes) · 25 items -> H-kind
              | H-kind frozen (SHA-256) before new mining
PHASE II  Confirmation   S1 45 · S2 41 · S3 40 · S4 36 items; blind GPT coders; blind re-description I (S1+S2);
                         Claude re-coding (S1-S3); triage tests
PHASE III Robustness     S5 61 items (new repositories) · S6 64 items (TypeScript, Python) · cue-free re-description II (S3-S5)
                         post-hoc analyses
                         open-weight re-coding (222) · contamination (222) · pending: human validation (120 + 24 cue-free)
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

**Packages.** Each item package contains only the parent state: a contract excerpt and at most 8 implementation files. It contains no fix, commit message, date, SHA or history. The miner, who knew the direction, chose the implementation files. This is a leakage path that the re-descriptions of Sections 6.2–6.3 do not remove, because the blind writers read the same packages; Section 6.5 checks whether the composition of the packages differs by direction or kind.

**Roles.** Every role was a fresh LLM session confined to one package directory (Table 2). Coders, labellers, writers and matchers did not know the hypotheses or the directions. GPT-family roles ran as Codex sessions (gpt-6.1-sol, high reasoning effort); Claude-family roles ran as fresh-context Claude Sonnet subagents. We did not record snapshot identifiers beyond these product names (Section 9.4); the dates on which each study ran bound the model versions used ([[DATES-OF-USE: per-study run dates from the repository history]]).

**Table 2.** Roles. "Hypothesis" and "direction" state whether the role knew them.

| Role | Hypothesis | Direction | Sees |
|---|---|---|---|
| Miner | no | yes (writes the key) | repository history |
| Kind coder (two per sample and family) | no | no | proposition + package |
| Proposition-only coder | no | no | proposition only |
| Direction-blind writer | no | no | operation + package |
| Matcher | no | no | the writer's and the miner's propositions |
| Triage labeller | no | no | proposition + package |

**Protocol controls.** Every plan, task text, package tree and scorer was SHA-256 frozen and committed before the run that used it; every freeze was re-verified before scoring. Boundary compliance was audited in every log or transcript; all incidents (listing another coder's file *names*, comparing files across items within a batch, wrong-path probes) are disclosed in the per-study results and none exposed a direction or a hypothesis. One frozen scorer received a one-line mechanical fix before it printed any result (Section 9.2).

### 4.4 Measures

**Final kind.** Two coders of the same family code each item independently. If they agree, that is the final kind; otherwise the item is UNCLEAR and excluded from the 2 × 2 tables (and reported).

**Repair direction.** SPEC or IMPL, from the miner's key. The single BOTH item is excluded from the primary analyses.[^both]

[^both]: Its GPT final kind is UNCLEAR, so counting it as SPEC or IMPL leaves every GPT-kind table unchanged. Its Claude final kind is ACCIDENTAL; the Claude-kind tables exclude it (counted as IMPL, S1's Claude accidental arm would be 0/12; as SPEC, 1/12).

**Agreement.** We report Cohen's κ and keep three quantities apart: *intra-model consistency* (two sessions of the same model family), *inter-model agreement* (final kinds of two families), and *human reliability* (pending, Section 6.4).

### 4.5 Analyses

**Pre-registered per-sample tests.** For each sample, a one-sided Fisher exact test of P(SPEC | DELIBERATE) > P(SPEC | ACCIDENTAL) at α = 0.05, with Wilson 95% intervals for proportions and Haldane–Woolf intervals for odds ratios. Each plan states a minimum arm size below which the verdict is INSUFFICIENT; the minimum was 8 items per arm in S1, S3 and both direction-blind re-descriptions, 5 in S4, S5 and the cross-family re-coding, and 10 in the two pending studies (Appendix A, Table A2). The inconsistency arose because thresholds were set per plan; all verdicts follow the threshold frozen in the corresponding plan. Every PASS verdict had at least 10 items in each arm, so none depends on the lower minimum of 5. Cluster-level tables, in which each fix cluster takes its majority kind and majority direction and ties are dropped, were part of the pre-registered primary PASS criterion in S4, S5 and the cross-family re-coding. The S3 cluster table was computed post hoc; S1 and S2 have none.

**Primary summary for this article (post hoc).** Per-sample tests treat items as independent and give enormous odds-ratio intervals when a cell is zero. We therefore summarise the five disjoint samples by the pooled risk difference P(SPEC | DELIBERATE) − P(SPEC | ACCIDENTAL), with a repository bootstrap pooled across samples: the 36 repositories are resampled, and a resampled repository brings its items from every sample in which it occurs (10,000 replicates, seed 1). This accounts for the 13 repositories that occur in more than one sample (Section 9.3); no fix commit occurs in more than one sample. We report the same interval at fix level (one row per fix with its majority kind), and the odds ratio second. A DerSimonian–Laird random-effects meta-analysis of the per-sample Haldane-corrected log odds ratios [DerSimonian1986] and a Mantel–Haenszel odds ratio are secondary. All of these analyses were specified after the samples were scored. A mixed-effects logistic regression with random intercepts for repository and fix cluster was prepared before it was run; it was degenerate, and we report a penalised fix-level model as a check (Section 5.3).

**Overlap.** Robustness studies re-describe or re-code items of S1–S5; they are measurement checks, not new samples.

**Triage metrics.** Macro-F1 over SPEC and IMPL, with any other label or an abstention counted as a miss; decided accuracy and coverage are reported alongside, because macro-F1 penalises abstention by construction. Pre-registered comparisons between methods used exact sign or McNemar tests on discordant items.

**Multiplicity.** The kind association is tested once per sample and family, and every such test passed whenever its arms met the minimum size; no correction changes that. For the triage comparisons we apply Holm's procedure post hoc (Section 7).

---

## 5 RQ1: Does Divergence Kind Predict the Repair Direction?

### 5.1 Origin of the hypothesis (Phase I)

In the first real-fix triage benchmark (Section 7.1), both the LLM and the codebook failed on two items where a lenient contract (an optional field, a default) met deliberately strict code and the developer tightened the contract. Post-hoc coding of the 25 Phase I items, done by the LLM supervisor with knowledge of the directions, suggested a general pattern: deliberate divergences were repaired in the contract, accidental ones in the code. When the blind coders of S1 later coded these 25 items alongside S1 (without knowing which were which), they gave 11/15 vs 0/10. Because the hypothesis was formed on these items, they are exploratory only. The hypothesis H-kind was frozen before any confirmatory sample was mined:

> **H-kind.** P(SPEC | DELIBERATE) > P(SPEC | ACCIDENTAL).

### 5.2 Per-sample confirmatory tests

Table 3 gives the result for each sample with the GPT-family coders who coded it first. Every pre-registered per-sample test (S1, S3, S4, S5) passed; S2 is reported descriptively here and tested pooled with S1 in Section 6.2.

**Table 3.** Kind × direction per confirmatory sample (GPT-family final kinds; item level). OR: Haldane–Woolf. Fisher one-sided p as pre-registered. Clusters: majority rule; part of the pre-registered PASS criterion in S4 and S5, post hoc in S3ᵇ.

| Sample | DELIBERATE → SPEC | ACCIDENTAL → SPEC | OR [95% CI] | p | Clusters |
|---|---|---|---|---|---|
| S1 | 26/33 = 0.79 | 0/11 | 81.3 [4.3, 1545.3] | 4 × 10⁻⁶ | — |
| S2 | 23/28 = 0.82 | 0/13 | 115.4 [5.9, 2252.0] | 4.9 × 10⁻⁷ ᵃ | — |
| S3 | 19/24 = 0.79 | 2/13 = 0.15 | 16.3 [3.1, 86.0] | 2.7 × 10⁻⁴ | 7/11 vs 1/9, p = 0.025 ᵇ |
| S4 | 17/17 = 1.00 | 3/19 = 0.16 | 165.0 [7.9, 3444.6] | 1.3 × 10⁻⁷ | 11/11 vs 2/13, p = 3.1 × 10⁻⁵ |
| S5 | 33/43 = 0.77 | 1/18 = 0.06 | 37.2 [6.1, 226.5] | 2.2 × 10⁻⁷ | 22/29 vs 1/13, p = 4.7 × 10⁻⁵ |
| **Pooled (descriptive)** | **118/145 = 0.81** | **6/74 = 0.08** | | | |

ᵃ S2 has no pre-registered test of its own. Its pre-registered confirmatory test is the direction-blind test pooled with S1 (Section 6.2). The miner-text coding shown here was reported descriptively in the hybrid-triage study.
ᵇ Post hoc (exploratory analysis of S3); the S3 cluster sensitivity frozen before the blind runs concerned the triage tests only.

In S1, the sensitivity analyses pre-registered with the test also held: restricted to the miner's highest confidence (12/16 vs 0/5) and excluding items cross-flagged with another item (19/24 vs 0/10). So did a descriptive popularity split (repositories below 500 stars: 12/16 vs 0/6; at or above: 14/17 vs 0/5). Leaving out any single repository, the largest p was 6.7 × 10⁻⁵ in S1 and 8.7 × 10⁻⁶ in S5; in the pooled data, the risk difference ranged from 0.719 to 0.756 (post hoc).

### 5.3 Size of the association across samples

Table 4 gives the pooled summary, risk difference first.

**Table 4.** Pooled association over the five disjoint samples (223 items, 36 repositories, 149 fix clusters). *Post hoc.* Intervals: repository bootstrap pooled across samples (10,000 replicates). Fix level: one row per fix with its majority kind.

| Kinds from | Pooled table | Risk difference [95% CI] | Fix-level table | Fix-level RD [95% CI] | OR, Haldane [95% CI] |
|---|---|---|---|---|---|
| GPT family | 118/145 vs 6/74 | **0.733 [0.611, 0.840]** | 71/92 vs 4/55 | 0.699 [0.567, 0.812] | 45.4 [18.4, 247] |
| Claude family | 118/138 vs 2/74 | 0.828 [0.721, 0.915] | 72/90 vs 2/54 | 0.763 [0.627, 0.880] | 168 [53, 1359] |

**Figure 2 (specification).** Two panels, one row per disjoint sample (S1–S5). Left: risk difference per sample from Table 3, with the pooled risk difference and its pooled-bootstrap interval as a diamond. Right: log odds ratio (Haldane-corrected) with 95% CI, GPT kinds as filled squares and Claude kinds (S1 81.3, S2 208.1, S3 34.3, S4 385.0, S5 196.4) as open squares.

A deliberate divergence was repaired in the contract with probability about 0.81, an accidental one with probability about 0.08. The pooled repository bootstrap places the difference between 0.61 and 0.84, barely wider than a bootstrap that resamples repositories within samples ([0.618, 0.833]), so the repositories shared between samples matter little for the risk difference. The odds ratio is unstable because the accidental-SPEC cell has 6 items; its bootstrap upper bound is 247. The secondary random-effects meta-analysis gives OR 40.3 [14.9, 109.4] with GPT kinds and 98.2 [29.4, 327.9] with Claude kinds, and the Mantel–Haenszel ORs are 83.4 and 346.8. The samples point the same way, but with five sparse tables Cochran's Q [Cochran1954] (2.67 and 2.22 on 4 degrees of freedom), which has low power with few studies [Higgins2002], cannot show that heterogeneity is absent.

**Model-based check (post hoc).** The planned mixed-effects logistic regression (direction ~ kind, random intercepts for repository and fix cluster; 219 kind-decided items, 35 repositories, 147 fixes with GPT kinds) is degenerate. Direction is a fix-level attribute: none of the 147 fixes contains items with different directions, so the fix-level variance is not identifiable and the maximum-likelihood odds ratio has no meaning; weakly informative priors do not remove this at item level. A penalised model at the level where direction varies (one row per fix with its majority kind, a random intercept for repository, sample as a fixed effect) gives OR 103.8 [22.2, 485.5] (95% Wald) with GPT kinds and 190.6 [35.1, 1034.9] with Claude kinds, on the fix-level tables of Table 4. It agrees in direction with the bootstrap and is larger because the accidental arm is nearly separated.

The per-sample tests are the confirmatory evidence, since each sample could have failed on its own; the pooled summary describes the size of the association with clustering respected.

### 5.4 What the association contains: the deliberate arm

The rule "ACCIDENTAL → IMPL" was correct for 68 of 74 accidental items (0.92) pooled over the five samples, and for 44 of 50 (0.88 [0.76, 0.94]) in S3–S5. This arm is close to expected by construction: a divergence that a reader attributes to an oversight is, unsurprisingly, usually fixed in the code. The empirical content of the association lies elsewhere: in the deliberate arm, in the fact that kind can be judged blind from the parent state (Sections 6.2–6.3), and in the exceptions (Section 8.3).

The rule "DELIBERATE → SPEC" was correct for 118 of 145 deliberate items (0.81); in S5 alone, 33/43 (0.77 [0.62, 0.87]). One deliberate divergence in five was therefore repaired in the code, and this rate depends on the type of divergence (post hoc; coarse types mapped from the miner's divergence labels, Section 6.6). Deliberate divergences of route or method, enumeration, authentication or scope, and required/optional flags were all repaired in the contract (38 of 38 items). Deliberate response-schema divergences were repaired in the contract in 48 of 59 cases (0.81), but deliberate status-code divergences in only 8 of 15 and parameter name or location divergences in 6 of 12.

**Answer to RQ1.** Yes. In five disjoint samples (four with their own pre-registered test, and S2 tested pooled with S1), deliberate divergences were repaired in the contract far more often than accidental ones: risk difference 0.73 [0.61, 0.84] with a repository bootstrap pooled across samples, 0.70 [0.57, 0.81] at fix level, and a penalised fix-level model agrees. Accidental → code is close to a rule and close to expected by construction; deliberate → contract is a strong tendency whose strength depends on the type of divergence.

---

## 6 RQ2: Is the Association an Artefact of the Measurement?

### 6.1 What the miner's wording contains (RQ2a)

The propositions coded in Table 3 were written by a miner who knew the repair direction. Two observations show that this matters.

*The kind is recoverable from the wording alone.* In S1, a coder who saw only the one-line proposition, without any files, reproduced the final kind of all 44 primary items (κ = 1.000) and therefore the same 26/33 vs 0/11 table. This control was added after the primary result, but its analysis and interpretation rule were frozen before it ran. It shows that, for these items, the association cannot be attributed to reading code. It leaves two explanations: kind is an inherent property of the described behaviour, or the miner phrased the behaviour in a way that encodes the direction.

*The wording carries causal and omission vocabulary* (post hoc). We counted propositions containing omission or causal cues (for example *omit*, *never*, *missing*, *without*, *unhandled*, *does not handle/set/check*, *null*, *exception*). Cues appeared in 44 of 74 accidental propositions (59%) but in 33 of 145 deliberate ones (23%). They also appeared in 47 of 98 IMPL-direction propositions (48%) against 33 of 124 SPEC-direction ones (27%), which is consistent with direction-aware phrasing. Nevertheless, among the 142 propositions without any cue the association remained strong: 88/112 vs 3/30 (OR 28.4 [8.6, 94.1]). With Claude kinds it was 87/106 vs 2/30 (OR 51.2 [12.8, 203.9]). This list, the broader banned list of Section 6.3 and the narrow error-mention list of Section 6.5 serve different purposes and are defined in the archived scripts.

These observations motivated two pre-registered re-descriptions.

### 6.2 Direction-blind re-description of S1 and S2 (pre-registered)

**Design.** A writer who knew neither the direction nor the miner's text received only the operation and the parent package and wrote its own proposition, or NONE if it found no mismatch. A matcher compared each writer proposition with the miner's and judged whether they described the SAME divergence, a PARTIAL overlap, a DIFFERENT divergence, or NONE. Fresh coders then coded the writer's propositions with the files. The primary population is SAME items with SPEC or IMPL truth.

**Results.** On S1, the kind code was unchanged on all 35 SAME items, but the accidental arm had only 6 items (22/29 vs 0/6, p = 0.0011), below the pre-registered minimum of 8, so the verdict was INSUFFICIENT. A single further look, disclosed as an amendment decided after this result, added S2 under the identical pipeline. Pooled over S1 and S2, the pre-registered test passed: 39/48 = 0.81 [0.68, 0.90] vs 0/10 [0.00, 0.28], OR 87.3 [4.7, 1626], p = 1.8 × 10⁻⁶. Sensitivity analyses also held (SAME + PARTIAL: 43/54 vs 0/11; all non-NONE: 47/68 vs 1/12, p = 0.0001). Excluding the three items whose licence status is closest to a repository's later restrictive licence leaves 37/46 vs 0/10 (p = 2.6 × 10⁻⁶).

**Observations.**
- In S2, a coder reading the blind writer's propositions *without* files agreed with the final code at only κ 0.488, and in two S2 items coding from the miner's text alone would have put a SPEC item into the accidental arm; the files therefore mattered.
- A post-hoc suggestion from S1 that blind readers miss accidental divergences more often was not confirmed by the pre-registered replication on S2 (5/11 vs 8/26, p = 0.31), and we retract it.

### 6.3 Cue-free, direction-blind re-description of S3–S5 (pre-registered)

The re-description above covered only S1 and S2. S3–S5 were coded from miner propositions, which left the later replications exposed to authoring leakage. We therefore repeated the design on all 137 S3–S5 items with a stricter wording rule: the writer had to describe only externally observable behaviour (what the implementation returns, accepts, rejects, sets or serialises) and was forbidden a frozen lexicon of causal and omission words (for example *omit\**, *missing*, *without*, *unhandled*, *null*, *exception*, *oversight*, *because*; literal status codes were allowed). Two matchers worked independently; the primary match is the first matcher's. All roles were fresh-context Claude Sonnet sessions, because the GPT-family tool was unavailable at the time; this is a pre-registered limitation.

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
- *The SAME filter does not select by direction*: 40 of 75 SPEC items (53%) and 35 of 62 IMPL items (56%) were SAME. Nor does it select strongly by kind: 49 of 84 items originally coded DELIBERATE and 26 of 50 coded ACCIDENTAL were SAME.
- *All coded items, regardless of match*: 62/95 vs 9/35 (p = 5.9 × 10⁻⁵).
- *Negative control.* Where the blind writer described a DIFFERENT divergence from the one the developer repaired, we found no association: 22/44 vs 6/9 (one-sided p = 0.90; Haldane OR 0.5 [0.1, 2.2]). The accidental arm has only 9 items, so this null result is weak. It is consistent with kind predicting the direction of *the repaired divergence itself*, rather than a repository-level tendency or a wording artefact that would attach to any divergence described in the same package, but it does not show this.

**An elicitation property.** For 62 of the 137 items (45%), the blind reader of the parent state did not describe the divergence the developer later repaired: it described a different one in 54 items (39%), only a partly overlapping one in 3, and none in 5. The two independent matchers agreed on all 54 DIFFERENT judgements (the second matcher called 3 further items DIFFERENT). Static discovery therefore finds many divergences that nobody fixed. This is a property of the elicitation step, not of the association (Section 8.1).

### 6.4 The coding instrument: consistency, cross-family agreement and human validation (RQ2b)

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
| Open-weight pair (14B/8B) | — | — | 0.096 within pair; 0.245 vs GPT final kinds | — |

**Cross-family re-coding (pre-registered).** Two Claude coders re-coded all 125 confirmatory items of S1–S3 (the BOTH item excluded). The association held: 67/81 vs 1/39 (p = 2.1 × 10⁻¹⁸; clusters 38/51 vs 1/30, p = 7.1 × 10⁻¹¹). In S4 and S5, Claude coders were part of the original pre-registration: 17/17 vs 1/17 (p = 7.7 × 10⁻⁹) and 34/40 vs 0/18 (p = 3.0 × 10⁻¹⁰; clusters 23/28 vs 0/12, p = 1.1 × 10⁻⁶). Cross-family agreement was 0.88–1.00. Both families read the same miner propositions, so this agreement cannot by itself rule out a shared textual cue; the direction-blind re-descriptions (Sections 6.2–6.3) address that cue.

**Human validation (pre-registered, in progress).** Two annotators familiar with REST and OpenAPI, both members of the project team, independently code 120 items drawn from the 222 SPEC/IMPL confirmatory items by stratified random sampling with proportional allocation per sample, after a 10-item calibration round on separate items. They see only the proposition, the contract excerpt and the implementation files, under shuffled identifiers, never the direction or the LLM codes; both know the hypothesis. Disagreements are settled by joint discussion between the two annotators, without directions. The pre-registered hypotheses are: human κ ≥ 0.60 (H-HV-1); the association holds with human consensus kinds (one-sided Fisher p < 0.05 and cluster-bootstrap RD interval excluding 0; INSUFFICIENT if an arm has fewer than 10 items) (H-HV-2); and κ ≥ 0.60 between the human consensus kinds and the GPT final kinds (H-HV-3; κ against the Claude kinds is descriptive).
- H-HV-1: [[PENDING-HV: κ A–B = …, 95% CI […]; verdict]]
- H-HV-2: [[PENDING-HV: P(SPEC|DELIBERATE) …/… vs P(SPEC|ACCIDENTAL) …/…; p; RD CI; verdict]]
- H-HV-3: [[PENDING-HV: κ human–GPT = …; κ human–Claude = …; verdict]]
- H-HV-2 per annotator (secondary, amendment 1): [[PENDING-HV: annotator A alone …/… vs …/…; annotator B alone …/… vs …/…]]
- Cue-free arm (descriptive, amendment 1): [[PENDING-HV: kind × direction on the 24 cue-free items; κ A–B]]
- Descriptive: [[PENDING-HV: confusion matrices; rule precision under human kinds; specificity κ; per-sample breakdown]]

**Amendment 1 (approved and hash-frozen before any human label existed).** (i) *Cue-free arm.* After the main items, both annotators code 24 further SPEC/IMPL items from outside the main and calibration sets (6 from S1, 3 each from S2–S4, 9 from S5), each shown with its direction-blind proposition (Sections 6.2–6.3) whose primary match is SAME and which contains no banned cue. For S1 and S2 the blind writer worked without the wording ban, so only propositions that pass the cue check were admitted. The arm is descriptive. (ii) *Adjudication.* Joint discussion between the two annotators replaces adjudication by a third person. Because both annotators know the hypothesis, a discussed consensus could drift towards it; as a mitigation, H-HV-2 is also reported for each annotator's kinds alone, with its frozen test and no adjudication.

In the main 120 items the annotators read the miner's propositions, as the LLM coders of Table 3 did; the small cue-free arm is the only human check that bypasses the miner's text (Section 9.1).

**Open-weight replication (pre-registered).** Open-weight models re-coded all 222 SPEC/IMPL confirmatory items from the same material and task (temperature 0, fixed seed, one non-agentic context). H-OM-1 tests the association with open-model final kinds; H-OM-2 requires κ ≥ 0.60 against the GPT final kinds. **Deviation, recorded before any output:** the planned 70B- and 30B-class models exceed the 15 GB GPU, so the primary pair is `qwen2.5:14b-instruct` (4-bit) and `llama3.1:8b-instruct` (8-bit), with a 45,000-character context budget instead of 60,000; the secondary pair is the Qwen model under two prompt variants. Items, task text, scorer and rules were unchanged.
- Context and parsing: the budget truncated 176 items; in 119 no implementation text was visible (post hoc). Parse failures: 5 of 444 answers in the primary pair, none in the secondary.
- H-OM-1: INSUFFICIENT in both pairs; the models almost never chose ACCIDENTAL. Primary final kinds: 49 DELIBERATE, 4 ACCIDENTAL, 169 UNCLEAR (within-pair κ 0.096; SPEC 35/49 vs 1/4); secondary: 150, 1 and 71 (κ 0.302).
- H-OM-2: FAIL. κ against the GPT final kinds was 0.245 (41/53 agree; Claude 0.265) for the primary pair and 0.033 (109/151; Claude 0.037) for the secondary. An addendum ran the H-OM-2 block that the frozen scorer skipped after an INSUFFICIENT H-OM-1 (deviation D5).
- The preference for DELIBERATE persisted on the 46 items that fitted the budget whole (20 vs 1 and 39 vs 1; post hoc), so truncation does not explain it alone. A partial rerun of one coder elsewhere reproduced 169 of 171 kinds (κ 0.949) but only 96 raw answers byte for byte.

This is a failed replication with small models, not evidence against the association; a 32B- or 70B-class run with full context would be stronger.

**Contamination (pre-registered).** All repositories are public, so a coder that had seen a post-fix file could recognise which side changed. The *main control*, H-C4, re-tests the association on the 81 items (53 fixes, 24 repositories) fixed after the open models' latest release date (2024-09-19); fix dates are known for all 222 items. H-C4 uses the open-model kinds; the same split on the GPT kinds is a secondary analysis and protects those coders only if their unrecorded training cut-offs precede the fixes. The *memorisation probes* (H-C1 to H-C3) ask the open models, without item files, for the direction and the fix commit's subject line, with and without the repository name.
- H-C1 and H-C2: no signal. Given only repository and operation, both models always answered IMPL (accuracy 0.441; majority rate 0.559), and naming the repository did not raise accuracy (McNemar p = 0.31 and 1).
- H-C3: a small signal for Qwen, whose guessed fix subjects overlapped the true ones slightly more when the repository was named (mean excess token F1 0.015, p = 0.027; Llama p = 0.84), but no subject was reproduced exactly or near-exactly (0 of 222): familiarity with the repositories, not recall of the fixes.
- H-C4: INSUFFICIENT with open-model kinds (14/19 vs 0/0). With GPT kinds the association held on the post-release items: 38/51 vs 3/30 (p = 9.4 × 10⁻⁹; RD 0.645 [0.411, 0.840]).

### 6.5 Trivial cues, direction keys, packages and selection (RQ2c)

**A trivial textual baseline fails** (post hoc). If the association merely reflected that "server errors are bugs", a rule that predicts IMPL whenever the proposition mentions a server error or exception (for example *5xx*, *exception*, *null pointer*, *stack trace*, *crash*) and SPEC otherwise should do about as well as the kind rule. Only 19 of 223 propositions contain such a mention. On the 219 items with a decided GPT kind, the error-mention rule reached macro-F1 0.422 (accuracy 0.557), against 0.841 (accuracy 0.849) for the kind rule; with Claude kinds, 0.423 against 0.891. Among items with *no* error mention, the association was 108/130 vs 6/71 (OR 48.6 [19.3, 122.6]); with Claude kinds, 108/125 vs 2/69 (OR 167.4 [43.0, 652.0]). A mechanically extracted, code-level operationalisation of kind remains future work (Section 9.2).

**Selection funnel** (post hoc, descriptive). Table D1 summarises the miner's decisions in the rounds that logged reason codes: 4,603 decisions on 4,498 unique candidates (in S4 and S5 an accepted candidate can carry extra per-operation rows for operations dropped by the fix cap). 134 candidates were accepted. The first mining round of S1 logged only a status: 892 candidates, 15 accepted, 674 rejected and 203 deferred. Appendix D gives the reasons per round. 184 candidates were rejected as `BOTH_CHANGED_TO_NEW_BEHAVIOUR`: both artifacts were changed to a *new* behaviour. Whether these commits also resolved a pre-existing mismatch was not established; 135 of the 184 reason texts describe new behaviour and only 4 mention a mismatch, so most read as feature or behaviour changes rather than alignment fixes. A both-sided repair of a pre-existing mismatch was accepted (the single BOTH item), but the BOTH rejections have not been coded for kind.

Two consequences follow. First, the study cannot estimate how often each direction occurs in practice: S5 reviewed 947 of its 12,832 pool candidates (7.4%), and the cue-ranked pools favour commits whose authors described them as contract fixes. Second, if some of the 184 BOTH rejections were both-sided repairs of pre-existing mismatches to which kind related differently, the binary outcome would describe only part of the phenomenon; coding them is planned (Section 9.3).

**Miner confidence** (post hoc). The miner was less confident about IMPL directions than about SPEC directions: confidence 2 (of 3) for 66 of 98 IMPL items (67%) against 58 of 124 SPEC items (47%). The association held in both confidence strata: 53/65 vs 5/56 at confidence 2 (OR 40.1 [13.7, 117.2]) and 65/80 vs 1/18 at confidence 3 (OR 49.3 [8.5, 285.7]). Uncertain direction keys therefore do not drive the result.

**Direction keys against the fix diffs** (post hoc). Because the outcome itself was produced by the LLM miner, we checked it mechanically against the developers' commits. Every SPEC fix touches a file in its package's contract tree (124 of 124), and 97 of 98 IMPL fixes touch a file in its implementation tree. A rule that calls a fix SPEC if it touches only contract files and IMPL if it touches only implementation files agrees with the miner's key on 140 of the 180 items where no single file belongs to both trees, contradicts it on none, and cannot decide 40 items, where both trees or neither were touched. The check is file-level, not hunk-level, and excludes test files by a path heuristic; the 40 undecided items still need a hunk-level or human check (Section 9.1).

**The miner's choice of package files** (post hoc). Within the IMPL arm, the fix touched an implementation file of the package for 27 of 27 deliberate and 67 of 68 accidental items, so file choice cannot produce the kind difference there. Package sizes were similar across direction × kind (median 3–4 implementation files and 1 contract file); the exception is the six accidental items repaired in the contract, with a median of 1 implementation file. In the SPEC arm, packages contain a fix-touched implementation file only when the fix also changed code (49 of 124, including annotation-style contracts where the contract is the code). Subtler effects of file choice are not excluded (Section 9.1).

**Contract style** (post hoc, descriptive). In code-first items (68 items with an annotation surface), the association was 34/41 vs 0/27; in design-first items (155 with a checked-in specification file), 84/104 vs 6/47. The association appears in both strata. All six accidental items repaired in the contract are design-first. Accidental divergences were proportionally more frequent in code-first items (27 of 68) than in design-first items (47 of 155).

### 6.6 Does kind add information beyond divergence type or the LLM's guess? (RQ2e, post hoc)

*Beyond divergence type.* A simpler explanation is that direction depends on *where* the divergence is (a route, a status code, a response schema), which a tool can observe mechanically. We mapped the miner's 67 free-text divergence labels to nine coarse types (status, response schema, enumeration, required/optional, request-body validation, parameter name or location, route or method, auth or scope, other) from the label text only; the analyst had already seen a note that named the direction of seven labels, so the mapping is not fully blind. Within types the association was undiminished: Mantel–Haenszel OR 48.7 [16.7, 141.7] against a crude 45.4, and risk difference 0.70 (pooled repository bootstrap [0.54, 0.81]); leaving out any repository, the OR stayed at 39 or above. In leave-one-out prediction, kind had a lower log-loss (0.423) than the coarse type (0.629) or the fine labels (0.475); adding kind to the type improved the log-loss by 0.23 [0.12, 0.34], and adding it to the fine labels by 0.07 [0.02, 0.12], while adding the type to kind added nothing reliable. Any direction leakage in the miner's labels would favour type, not kind.

*Beyond the LLM's direction guess.* On S3–S5, where a forced-choice LLM labeller (Section 7) predicted each direction from the same proposition and package, the kind rule and the LLM agreed on 112 of 134 items. Within the LLM's predictions the kind association appeared to remain (Mantel–Haenszel OR 8.9 [2.5, 31.1]), but all nine items on which kind was right and the LLM wrong come from one fix commit. Without that repository there is no association within the stratum where the LLM predicted IMPL (deliberate 0/9 vs accidental 3/47 repaired in the contract), and at fix level the Mantel–Haenszel OR is 1.4 [0.1, 15.5]. Adding kind to the LLM's guess changed the leave-one-out log-loss by 0.04 [−0.06, 0.17]. On these 134 items (about 86 fixes), kind and the LLM's guess are near-redundant, although a modest gain from kind cannot be ruled out. We read kind as an interpretable account of what the LLM's guess tracks (intended behaviour versus oversight), not as a predictor that beats it.

### 6.7 Generalisation to new repositories (RQ2d)

S5 is the strongest single replication: 20 repositories selected by metadata only and never used before, with a new frozen pool and the usual caps. It yielded 61 items (SPEC 34, IMPL 27) from 42 fixes in 15 of the 20 repositories. The association held with both families at item and cluster level (Sections 5.2 and 6.4), when leaving out any single repository (largest p 8.7 × 10⁻⁶), and under the cue-free re-description (24/30 vs 0/10, Table 5).

**New ecosystems (pre-registered; S6).** A sixth sample applied the cue-free blind design from the start to 16 mechanically selected TypeScript (Express, NestJS) and Python (FastAPI) services. Its review, limited by budget or by pool exhaustion, yielded 64 items (SPEC 35, IMPL 27, BOTH 2). A blind writer described each item; two matchers checked the description against the mined divergence (κ 0.94); two coders assigned kinds (κ 0.92). Where the description matched, the association held: 20/24 vs 0/12 (p = 1.5 × 10⁻⁶; RD 95% CI [0.59, 1.00]), in both ecosystems descriptively (12/15 vs 0/7; 8/9 vs 0/5), too small to test separately. All S6 roles were Claude models, so this sample lacks a second-family check.

**Answer to RQ2.** We found no measurement artefact that explains the association. It survived direction-blind re-description in two pooled tests that together cover every sample (cue-free in S3–S5, where only S5 was large enough to pass alone), a second model family, the removal of server-error vocabulary, both miner-confidence strata, both contract styles and stratification by divergence type, and it replicates on mechanically selected repositories and in TypeScript and Python services. The direction keys never contradict the fix diffs where the diff decides. Kind does not, however, demonstrably add information beyond a forced-choice LLM's direction guess. Human labels are pending ([[PENDING-HV]]). Small open-weight models could not test the association; with GPT kinds it held on fixes after their release (Section 6.4). The largest unresolved threats are that no human has yet coded kind or audited the 40 direction keys that the diffs cannot decide, and selection: candidates that changed both sides to a new behaviour were rejected.

---

## 7 RQ3: How Well Can the Repair Direction Be Triaged?

### 7.1 Earlier triage designs

We compared a zero-shot LLM labeller (LLM-abstain: it reads the proposition and the package and may answer SPEC, IMPL, BOTH, TEST or UNDECIDABLE) with an intent-evidence codebook that permits an attribution only when independent intent evidence supports it. On injected faults the LLM reached macro-F1 0.94 and the codebook 0.66–0.70; on 18 real fixes, 0.86–0.88 against 0.70–0.72. The codebook's extra abstentions cost coverage without buying accuracy, and its pre-registered safety criterion failed for one of two labellers. Two pre-registered attempts to use kind to correct the LLM then failed. On S1 + S2, a hybrid that overrides the LLM with "ACCIDENTAL → IMPL" changed one label, because the LLM was already right on accidental items (INSUFFICIENT; its residual errors were abstentions on deliberate items). On S3, a fallback that applies the kind rule only when the LLM abstains was right on 6 of 6 abstention pairs from one cluster (INSUFFICIENT) and lost all 8 discordant pairs against a forced-choice LLM (LLM-forced: it must answer SPEC or IMPL; reverse sign test p = 0.0039, resting on 2 of 21 clusters, p = 0.25).

### 7.2 Kind rule versus forced-choice LLM on new samples (pre-registered)

On S4, the kind rule (GPT kinds), the abstaining LLM and the forced-choice LLM made identical predictions on all 36 items (macro-F1 0.917 each; with Claude kinds, the kind rule reached 0.944 at coverage 0.94). The pre-registered comparison had no discordant items and was INSUFFICIENT. On S5, the forced-choice LLM beat the kind rule: macro-F1 0.93 against 0.81 (0.86 with Claude kinds at coverage 0.95), with all 7 discordant items going to the LLM (two-sided exact McNemar p = 0.016). Pooled over S3–S5, macro-F1 was 0.88 for the forced-choice LLM, 0.83 for the kind rule (coverage 0.98) and 0.82 for the abstaining LLM (coverage 0.96).

**Multiplicity** (post hoc). Only two pre-registered triage comparisons had enough discordant items to be evaluated (S3, S5). Both favour the forced-choice LLM, and both remain significant under Holm's procedure over the two (0.0039 ≤ 0.025; 0.016 ≤ 0.05); the S3 result rests on two clusters.

**Table 7.** Macro-F1 of triage methods by sample (two decimals; a / b = two labellers). Kind rule: DELIBERATE → SPEC, ACCIDENTAL → IMPL. The pre-registered comparisons and their verdicts are in Appendix A, Table A3.

| Data | Kind rule | LLM-abstain | LLM-forced | Combination |
|---|---|---|---|---|
| Injected faults (Phase I) | — | 0.94 | — | codebook 0.66 / 0.70 |
| 18 real fixes (Phase I) | — | 0.86 / 0.88 | — | codebook 0.72 / 0.70 |
| S1 (rule only) | 0.82 (majority baseline 0.37) | — | — | — |
| S1 + S2 | 0.85 | 0.91 / 0.90 | — | hybrid 0.91 / 0.90 |
| S3 (difference rests on 2 of 21 clusters) | 0.77 | 0.58 / 0.64 | 0.74 / 0.74 | fallback 0.65 / 0.70 |
| S4 | 0.92 | 0.92 | 0.92 | — |
| S5 | 0.81 | 0.90 | 0.93 | — |
| S3–S5 pooled | 0.83 (coverage 0.98) | 0.82 (coverage 0.96) | 0.88 | — |

**Answer to RQ3.** A zero-shot LLM with source access is a strong triage baseline, and an explicit intent-evidence codebook does not improve it. The accuracy of LLM triage on real fixes is unstable: the abstaining LLM ranged from macro-F1 0.575 to 0.917 across samples. The kind rule was more stable but not better: neither pre-registered attempt to combine it with the LLM beat the LLM alone, and pooled over the new samples the forced-choice LLM had the highest macro-F1. Kind explains why the LLM is right on accidental divergences and where it struggles on deliberate ones; it is not a better classifier, and it adds no measurable information beyond the LLM's guess (Section 6.6).

---

## 8 Discussion

### 8.1 Implications for tool builders

**Do not assume the implementation is wrong.** Contract repair was common in our cue-ranked samples (124 of 222 single-sided items). The proportion need not generalise (Section 6.5), but a tool that always proposes a code change would misroute such fixes.

**Accidental-looking failures can usually be routed to code.** 68 of 74 accidental divergences were fixed in the code. Most were not crashes but ignored parameters, missing mappings, wrong scopes and unset fields, which a fuzzer reports as schema violations or wrong status codes and which a status-code heuristic misses (Section 6.5).

**Deliberate-looking disagreements need a human decision, informed by the kind.** A clean, explicit rejection or response that contradicts the contract is more often a stale or under-specified contract, but about one deliberate divergence in five was still repaired in the code, and about half of the deliberate status-code and parameter divergences were (Section 5.4). Tools should surface the evidence for the kind (the guard, the explicit status, the declared route, with its location) next to any automatic verdict, so that the developer can check whether the code choice is still wanted. This recommendation is derived from our data; we have not tested whether showing the kind improves developers' decisions.

**Discovery and triage are different problems.** For 45% of the S3–S5 items, a blind reader of the parent state did not describe the divergence the developer repaired (Section 6.3), and the kind of an unrelated divergence showed no association with the fix that was made. Tools that discover divergences statically should not expect every finding to lead to a repair in either direction.

### 8.2 Implications for researchers

**Report LLM triage over many samples and clusters.** Our LLM labellers looked excellent on one sample and poor on the next because of a single repository; a single-sample evaluation can mislead by 0.3 in macro-F1. Evaluations should report results per repository and fix cluster and summarise them with cluster-aware statistics.

**Separate consistency, agreement and reliability.** Two sessions of one model agreed perfectly on several samples, and two model families agreed at κ 0.88–1.00. Neither shows that the construct is measured correctly; Table 6 therefore keeps them apart from human reliability.

**Control authoring leakage explicitly.** Whoever writes the item description in an LLM-coded study may know the outcome. A direction-blind writer, a matcher that keeps only descriptions of the same divergence, a mechanically enforced wording rule and a negative control on non-matching items together form a reusable design for this problem.

### 8.3 When the kind rule fails

**Deliberate divergences repaired in the code** (post hoc, descriptive; all 33 counter-examples are listed in the archive). These 27 items come from 21 fixes in 15 repositories, at most 4 from one repository. None concerns a route, an enumeration, an auth scope or a required flag. They are status codes (7 of 15 deliberate status items), parameter names or locations (6 of 12), response schemas (11 of 59), request-body validation (1 of 17) and other (2 of 4), and they are not tied to one contract style (12 of 54 deliberate items with a separate specification file, 8 of 50 with an OpenAPI file, 7 of 41 with code annotations). Typical cases are an explicit success status that differs from the documented one, a response written as a single object where the contract documents an array, and a documented header or filter parameter that the code interprets differently. In each, code written on purpose lost to a documented convention, perhaps because the intent changed or the contract was the clients' reference; we did not interview the developers. The Claude coders disagreed with DELIBERATE on 7 of the 27 (4 ACCIDENTAL, 3 UNCLEAR), so some cases are borderline.

**Accidental divergences repaired in the contract.** The six items come from four fixes in four repositories, all design-first: three concern request-body validation, two response bodies and one the location of a request parameter. The Claude coders agreed with ACCIDENTAL on only 2 of the 6, and the miner gave confidence 2 (of 3) to 5 of them, so coding or key errors are plausible. Human open coding of all 33 counter-examples is the most useful next step for the theory.

### 8.4 Is the association trivially true?

In part, yes. That an oversight is usually fixed in the code is close to a consequence of what "accidental" means, and we do not count the accidental arm as a discovery. Three things are not definitional.

First, the construct is judged *before* the fix, by readers who never see it. The claim is not that intended behaviour is kept, which would be a tautology, but that whether behaviour was written on purpose is recoverable from the parent state alone; the direction-blind re-descriptions show that this does not depend on the miner's knowledge of the fix (Sections 6.2–6.3).

Second, the deliberate arm is informative and not uniform. Four in five deliberate divergences were repaired in the contract: all of those concerning routes, enumerations, scopes and required flags, but only about half of those concerning status codes and parameter conventions (Section 5.4). This pattern says when intent in the code prevails over the contract and when it does not.

Third, the association is not explained by the obvious observable cues: a server-error rule performs at about chance, and kind adds information beyond the type of divergence (Sections 6.5–6.6). It does not add measurable information beyond an LLM's direction guess, which suggests that the guess tracks the same distinction between intended behaviour and oversight.

What remains open is whether a *mechanical* operationalisation of kind, extracted from code features such as explicit throws, guards, annotation constraints or framework defaults, would reproduce the association without any reader. We have not built one.

### 8.5 Scope of the claim

The claim covers single-sided repairs of pre-existing contract–implementation mismatches in open-source Java, Kotlin and Go REST services (and, in a smaller sample, TypeScript and Python), described and coded from static parent-state evidence. It does not cover commits that changed both sides, whether to new behaviour (184 rejected candidates, not coded) or to repair an existing mismatch; divergences observed only at runtime; other ecosystems, such as C#; or closed-source services.

---

## 9 Threats to Validity

We follow the taxonomy of Wohlin et al. [Wohlin2012].

### 9.1 Construct validity

**Repair direction is not fault location.** The truth label is the developer's decision, not an objective judgement of which artifact was wrong. Some contract repairs may legitimise a bug. The Phase I real-fix benchmark contains two such candidates (Section 5.1), and we have not quantified the phenomenon.

**LLM labels without human ground truth (pending).** Every kind code, proposition, acceptance decision and direction key was produced by an LLM. The human validation is pre-registered and frozen but not yet complete ([[PENDING-HV]]). Until it is, the evidence shows that LLMs from two families recover a consistent construct that predicts direction, not that this construct coincides with what developers or researchers mean by "deliberate". In the main sample the human annotators read the miner's propositions, so the study mainly validates the coding step; only the descriptive 24-item cue-free arm bypasses that text. Both annotators know the hypothesis and settle disagreements jointly, so consensus kinds are not hypothesis-blind; the per-annotator H-HV-2 analyses avoid the discussion. The direction keys agree with the fix diffs wherever a file-level rule can decide (140 of 180 items, no contradiction; Section 6.5); the 40 undecided items and the acceptance decisions have not been audited by a human, and a hunk-level or human check of the 40 is planned with the human validation.

**Authoring leakage.** The miner who wrote the primary propositions knew the direction, and its wording carries cues correlated with kind and with direction (Section 6.1). This threat is addressed by direction-blind re-descriptions in two pooled tests that together cover every sample, cue-free only for S3–S5 (Sections 6.2–6.3); per sample, only S5 was large enough to pass alone. The re-descriptions keep only SAME items (55% in S3–S5), and the package files were selected by the direction-aware miner. Coverage of the fix-touched files does not differ by kind within the IMPL arm, and package sizes are similar across direction and kind (Section 6.5), but only packages rebuilt by a mechanical rule would close this path.

**UNCLEAR items.** Items whose two coders disagreed are excluded from the tables. There were 4 such items among the 223 with GPT kinds and 10 with Claude kinds. In a worst-case assignment (post hoc), every UNCLEAR item with SPEC truth was moved to the accidental arm and every one with IMPL truth to the deliberate arm. The association remained: 118/148 vs 6/74 (risk difference 0.716) with GPT kinds, and 118/144 vs 6/78 (0.743) with Claude kinds.

### 9.2 Internal validity

**Single model family in the cue-free re-description.** Writer, matchers and coders of the S3–S5 re-description were all Claude sessions (Section 6.3); their kinds agreed with the original GPT kinds at κ 0.850.

**Hypothesis origin and forking paths.** The hypothesis came from post-hoc coding of the Phase I items, which are reported as exploratory only. All amendments and deviations are disclosed with their timing: two amendments to the first confirmatory plan before coding; a proposition-only control added after the primary result but frozen before it ran; a single further look in the first direction-blind study; a cluster-sensitivity addendum in S3, after mining and before any blind run; a mechanical scorer fix in S4 after the coder outputs were frozen and before any score was printed; and the continuation of S5's mining after a premature stop, decided without seeing directions. Some mining stages previewed candidates beyond their final review prefix, as documented in the mining reports; for S2, the preview covered 41 candidates beyond the prefix. The single further look is a form of optional stopping; splitting α equally over the two looks, which is more conservative than group-sequential boundaries such as Pocock's, the pooled test still passes (p = 1.8 × 10⁻⁶ < 0.025).

**Decisions taken by LLM agents.** The project used an LLM supervisor (Claude) that had access to the keys. Several methodological decisions were drafted by that supervisor under delegation from the human author: the single further look in the first direction-blind study, the S3 cluster addendum, the S5 mining continuation, the plans of the cue-free re-description, the human validation and the open-model replication, and the amendment to the human-validation plan, approved by the project owner before any human label existed (Section 6.4). Each was frozen before the data it governs were collected; the decision log is archived. The supervisor made no item-level judgement after opening the keys.

**Contamination and memorisation.** Many fixes predate the models' training cut-offs, and a coder or blind writer that had seen a post-fix file could recognise the changed side; stripping messages, dates and SHAs does not prevent this. The pre-registered split by fix date (Section 6.4) was INSUFFICIENT with open-model kinds and passed with GPT kinds (38/51 vs 3/30), but it protects the proprietary coders only if their unrecorded cut-offs precede the fixes. The memorisation probes, which test the open models only, found no verbatim recall. Identifier obfuscation is not planned.

### 9.3 External validity

**Selection.** Candidate commits were selected by correction cues and reviewed by an LLM miner. 184 candidates that changed both artifacts to a new behaviour were rejected, against 134 accepted (Section 6.5). Whether any of them repaired a pre-existing mismatch was not established, and no human has audited the miner's acceptance decisions. The study cannot estimate prevalence.

**Overlapping samples and clustering.** Re-descriptions and re-codings re-use items of S1–S5 and are not new evidence about the population. Items cluster within fixes (149 clusters for 223 items) and repositories (14 repositories at the cap of 10 items). Samples are disjoint in items and fixes but not in repositories: 13 of the 36 repositories occur in more than one of S1–S4, and 125 of the 223 items come from them (S1 28 of 45, S2 all 41, S3 30 of 40, S4 26 of 36, S5 none). The primary interval therefore resamples repositories across samples (Section 4.5); the per-sample meta-analysis, which treats samples as independent, is secondary. The planned mixed model was degenerate because direction does not vary within fixes; the penalised fix-level model agrees with the primary summary (Section 5.3).

**Ecosystems and contract styles.** The main corpus covers open-source Java, Kotlin and Go services, about one third code-first and two thirds design-first; S6 adds 64 TypeScript and Python items from 16 repositories, coded by one model family only. C# and industrial services are not represented.

**Static evidence only.** Upstream code was never executed. We do not know whether each divergence is observable at the API boundary, whether a fuzzer would report it, or what such a report would look like as input to triage. The pilot (Appendix B) used different, injected faults. An end-to-end study that replays parent versions under a fuzzer is the most important extension for practical claims.

### 9.4 Conclusion validity

**Small accidental arms and zero cells.** Per-sample accidental arms had 11–19 items, and two samples had no accidental item repaired in the contract, so per-sample odds-ratio intervals are very wide. We therefore summarise with risk differences and repository-bootstrap intervals.

**Post-hoc summaries.** All pooled summaries and the analyses of Sections 5.3–5.4, 6.1 and 6.5–6.6 were specified after the samples were scored. The confirmatory evidence consists of the pre-registered per-sample tests of S1, S3, S4 and S5 and the pooled direction-blind tests (S1 + S2, S3–S5), all of which passed. S2 has no pre-registered test of its own.

**One-sided tests and thresholds.** Kind tests were one-sided; every kind p-value is small enough that two-sided tests give the same conclusions, and the intervals in Table 4 are two-sided. Minimum arm sizes varied between plans (Appendix A, Table A2).

**Triage metrics.** Macro-F1 counts abstentions as misses and favours forced choice by construction; we report coverage and decided accuracy alongside. Each labeller ran once, so run-to-run variance is unknown.

**Reproducibility of the instruments.** The proprietary models were accessed through agentic command-line tools; we recorded product names but no snapshot identifiers, temperature or seed. Re-running our scorers reproduces our numbers from the frozen codes; it does not regenerate the codes. The open-weight replication provides a re-runnable instrument (Section 6.4).

---

## 10 Conclusion

When a REST API and its contract disagree, the side developers repair is strongly associated with the kind of divergence. Across five disjoint samples mined after the hypothesis was frozen, 223 items from 149 fixes in 36 repositories, deliberate divergences were repaired in the contract with probability about 0.81 and accidental ones with probability about 0.08 (risk difference 0.73 [0.61, 0.84], repository bootstrap pooled across samples). The association passed every pre-registered per-sample test, replicated on repositories never used before, held with a second model family, with direction-blind descriptions in pooled tests covering every sample, and within divergence types, and the direction keys agree with the developers' diffs. Its accidental arm is close to expected by construction; its content lies in the deliberate arm, where intent expressed in routes, enumerations, scopes and required flags always prevailed and intent expressed in status codes and parameter conventions prevailed only about half the time.

Kind does not beat a forced-choice LLM as a triage rule, and it adds no measurable information beyond that LLM's guess. It is best read as an interpretable account of what such a guess tracks, and as a check on automated triage. Testing and repair tools should treat contract repair as a first-class outcome and surface the evidence for the divergence kind.

A pre-registered human validation of the kind codes is pending ([[PENDING-HV]]); it is the decisive test of the construct. Re-coding with 14B/8B open-weight models was inconclusive, and memorisation probes found no recall of the fixes. The most valuable extensions are an end-to-end study from fuzzer reports on replayed parent versions, a mechanical operationalisation of kind, human open coding of the counter-examples, kind coding of the both-sided candidates, and a study of whether showing the kind helps developers.

---

## 11 Declarations

**Data availability.** An anonymised replication archive accompanies this submission ([[ARCHIVE-DOI: to be deposited before submission]]). It contains the plans and their freeze manifests, the task texts, the scorers and their tests, the mining scripts and review-decision logs, the keys, all blind codes and labels, every re-analysis script of this article with its output (Appendix A), and the human-validation, open-model and contamination kits. For every fix the archive lists the commit SHA, dates, subject and changed files; whether full-text fix diffs can be included depends on upstream licences ([[AUTHORS: decide whether to archive full fix diffs]]). The archive will also contain the project's commit history, so that the timing of each freeze can be checked independently ([[AUTHORS: confirm deposit of the git history, e.g. Software Heritage or Zenodo, or OSF timestamps of the freeze manifests]]). A reproduction script re-runs the frozen scorers of the confirmatory studies and reproduces their committed outputs byte for byte; a second script checks every file hash in the freeze manifests. **Upstream excerpts are licence-gated:** item packages contain excerpts of upstream code under the licence in force at each item's parent commit. All but two are under open-source licences (Apache-2.0, MIT, EPL-2.0, MPL-2.0, GPL-3.0, AGPL-3.0); two items (one in S2, one in S3) are under CC BY-NC 4.0 and are released for non-commercial research only. Excerpts are distributed only through the archive, with per-directory licence texts. Transcripts that echo upstream patches or credentials found in upstream code are withheld.

**Overlap with other work.** Two companion studies by the same authors, under review, examine REST behaviour changes without contract changes and access-control vulnerabilities. They use different research questions and different items; none of the 248 items of this article is analysed there. This article extends an unpublished conference-style manuscript of the same study; the cover letter lists the differences.

**Disclosure of AI use.** LLMs are measurement instruments in this study: GPT-family coders and labellers (Codex, gpt-6.1-sol) and Claude-family coders, writers and matchers (Claude Sonnet). Their roles, prompts and outputs are part of the method (Section 4) and of the archive. An LLM supervisor (Claude) drafted several plans under delegation from the human author, as listed in Section 9.2. LLM assistants (Claude and Codex) were used to write mining, packaging and scoring scripts, for independent numeric and claim reviews, and to draft and edit the text. The authors reviewed all generated content and take responsibility for it.

**Funding, ethics, conflicts of interest.** [[AUTHORS: funding statement; ethics statement for the human-validation annotators; competing interests]]

---

## References

*Keys `P…` and `arXiv…` are entries of the existing bibliography. New entries are listed with DOIs in `NEW_REFERENCES.md`.*

- [Aghajani2019] Aghajani E, Nagy C, Vega-Márquez OL, Linares-Vásquez M, Moreno L, Bavota G, Lanza M (2019) Software documentation issues unveiled. ICSE 2019. doi:10.1109/ICSE.2019.00122
- [Ahmed2025] Ahmed T, Devanbu P, Treude C, Pradel M (2025) Can LLMs replace manual annotation of software engineering artifacts? MSR 2025. doi:10.1109/MSR66628.2025.00086
- [Anvik2006] Anvik J, Hiew L, Murphy GC (2006) Who should fix this bug? ICSE 2006. doi:10.1145/1134285.1134336
- [Arcuri2019] Arcuri A (2019) RESTful API automated test case generation with EvoMaster. ACM TOSEM. doi:10.1145/3293455
- [Arcuri2021] Arcuri A (2021) Automated black- and white-box testing of RESTful APIs with EvoMaster. IEEE Software 38(3):72–78. doi:10.1109/MS.2020.3013820
- [Baltes2026] Baltes S, Angermeir F, Arora C, et al. (2026) Guidelines for empirical studies in software engineering involving large language models. Empirical Software Engineering 32(2), art. 64 (online 2026; issue dated 2027). doi:10.1007/s10664-026-10922-3
- [Bavaresco2025] Bavaresco A, et al. (2025) LLMs instead of human judges? A large scale empirical study across 20 NLP evaluation tasks. ACL 2025 (Short Papers), 238–255. doi:10.18653/v1/2025.acl-short.20
- [Barr2015] Barr ET, Harman M, McMinn P, Shahbaz M, Yoo S (2015) The oracle problem in software testing: a survey. IEEE TSE 41(5). doi:10.1109/TSE.2014.2372785
- [Cochran1954] Cochran WG (1954) The combination of estimates from different experiments. Biometrics 10(1):101–129. doi:10.2307/3001666
- [Corradini2022] Corradini D, Zampieri A, Pasqua M, Viglianisi E, Dallago M, Ceccato M (2022) Automated black-box testing of nominal and error scenarios in RESTful APIs. STVR 32(5). doi:10.1002/stvr.1808
- [Daniel2009] Daniel B, Jagannath V, Dig D, Marinov D (2009) ReAssert: suggesting repairs for broken unit tests. ASE 2009. doi:10.1109/ASE.2009.17
- [Deng2025LRASGen] Deng S, Huang R, Zhang M, Cui C, Towey D, Wang R (2025) LRASGen: LLM-based RESTful API specification generation. ACM TOSEM. doi:10.1145/3810241
- [DerSimonian1986] DerSimonian R, Laird N (1986) Meta-analysis in clinical trials. Controlled Clinical Trials 7(3):177–188. doi:10.1016/0197-2456(86)90046-2
- [DiLauro2021] Di Lauro F, Serbout S, Pautasso C (2021) Towards large-scale empirical assessment of web APIs evolution. ICWE 2021. doi:10.1007/978-3-030-74296-6_10
- [DiLauro2022] Di Lauro F, Serbout S, Pautasso C (2022) A large-scale empirical assessment of web API size evolution. Journal of Web Engineering 21(6). doi:10.13052/jwe1540-9589.2167
- [EdDouibi2017] Ed-douibi H, Cánovas Izquierdo JL, Cabot J (2017) Example-driven web API specification discovery. ECMFA 2017. doi:10.1007/978-3-319-61482-3_16
- [Ernst2023] Ernst NA, Baldassarre MT (2023) Registered reports in software engineering. Empirical Software Engineering 28(2). doi:10.1007/s10664-022-10277-5
- [Gilardi2023] Gilardi F, Alizadeh M, Kubli M (2023) ChatGPT outperforms crowd workers for text-annotation tasks. PNAS 120(30). doi:10.1073/pnas.2305016120
- [Golchin2024] Golchin S, Surdeanu M (2024) Time travel in LLMs: tracing data contamination in large language models. ICLR 2024. https://arxiv.org/abs/2308.08493
- [Hao2013] Hao D, Lan T, Zhang H, Guo C, Zhang L (2013) Is this a bug or an obsolete test? ECOOP 2013. doi:10.1007/978-3-642-39038-8_25
- [HatfieldDodds2022] Hatfield-Dodds Z, Dygalo D (2022) Deriving semantics-aware fuzzers from web API schemas. ICSE-Companion 2022. doi:10.1145/3510454.3528637
- [Herzig2013] Herzig K, Just S, Zeller A (2013) It's not a bug, it's a feature: how misclassification impacts bug prediction. ICSE 2013. doi:10.1109/ICSE.2013.6606585
- [Higgins2002] Higgins JPT, Thompson SG (2002) Quantifying heterogeneity in a meta-analysis. Statistics in Medicine 21(11):1539–1558. doi:10.1002/sim.1186
- [Kapoor2023] Kapoor S, Narayanan A (2023) Leakage and the reproducibility crisis in machine-learning-based science. Patterns 4(9). doi:10.1016/j.patter.2023.100804
- [Huynh2025RBCTest] Huynh H, Le Q, Nguyen TN, Nguyen T, Nguyen T, Nguyen V (2025) RBCTest: leveraging LLMs to mine and verify oracles of API response bodies for RESTful API testing. ICSE 2026 (per arXiv). https://arxiv.org/abs/2504.17287
- [Kim2024] Kim M, Stennett T, Shah D, Sinha S, Orso A (2024) Leveraging large language models to improve REST API testing. ICSE-NIER 2024. doi:10.1145/3639476.3639769
- [Kim2025AutoRestTest] Kim M, Stennett T, Sinha S, Orso A (2025) A multi-agent approach for REST API testing with semantic graphs and LLM-driven inputs. ICSE 2025, 1409–1421. doi:10.1109/ICSE55347.2025.00179
- [Kim2025LlamaRestTest] Kim M, Sinha S, Orso A (2025) LlamaRestTest: effective REST API testing with small language models. Proc. ACM Softw. Eng. 2(FSE):465–488. doi:10.1145/3715737
- [Lamothe2021] Lamothe M, Guéhéneuc YG, Shang W (2021) A systematic review of API evolution literature. ACM Computing Surveys 54(8):1–36. doi:10.1145/3470133
- [MartinLopez2021] Martin-Lopez A, Segura S, Ruiz-Cortés A (2021) RESTest: automated black-box testing of RESTful web APIs. ISSTA 2021. doi:10.1145/3460319.3469082
- [Panthaplackel2021] Panthaplackel S, Li JJ, Gligoric M, Mooney RJ (2021) Deep just-in-time inconsistency detection between comments and source code. AAAI 2021. doi:10.1609/aaai.v35i1.16119
- [Rong2025] Rong G, Yu Y, Liu S, Tan X, Zhang T, Shen H, Hu J (2025) Code comment inconsistency detection and rectification using a large language model. ICSE 2025, 1832–1843. doi:10.1109/ICSE55347.2025.00035
- [Sainz2023] Sainz O, Campos J, García-Ferrero I, Etxaniz J, Lopez de Lacalle O, Agirre E (2023) NLP evaluation in trouble: on the need to measure LLM data contamination for each benchmark. Findings of EMNLP 2023. doi:10.18653/v1/2023.findings-emnlp.722
- [Sallou2024] Sallou J, Durieux T, Panichella A (2024) Breaking the silence: the threats of using LLMs in software engineering. ICSE-NIER 2024. doi:10.1145/3639476.3639764
- [Tan2012] Tan SH, Marinov D, Tan L, Leavens GT (2012) @tComment: testing Javadoc comments to detect comment-code inconsistencies. ICST 2012, 260–269. doi:10.1109/ICST.2012.106
- [Wen2019] Wen F, Nagy C, Bavota G, Lanza M (2019) A large-scale empirical study on code-comment inconsistencies. ICPC 2019. doi:10.1109/ICPC.2019.00019
- [Wohlin2012] Wohlin C, Runeson P, Höst M, Ohlsson MC, Regnell B, Wesslén A (2012) Experimentation in software engineering. Springer. doi:10.1007/978-3-642-29044-2
- [Zhang2025LogiAgent] Zhang K, et al. (2025) LogiAgent: automated logical testing for REST systems with LLM-based multi-agents. https://arxiv.org/abs/2503.15079
- [Zheng2023] Zheng L, Chiang WL, Sheng Y, et al. (2023) Judging LLM-as-a-judge with MT-Bench and Chatbot Arena. NeurIPS 2023 Datasets and Benchmarks. https://arxiv.org/abs/2306.05685
- [Zhou2017] Zhou Y, Gu R, Chen T, Huang Z, Panichella S, Gall H (2017) Analyzing APIs documentation and code to detect directive defects. ICSE 2017. doi:10.1109/ICSE.2017.11
- Existing keys reused: [P001], [P002], [P003], [P004], [P006], [P018], [P019], [P032] (pinned to arXiv 2507.16044v4), [arXiv2512_08706], [arXiv2607_12101], [arXiv2609_27806] (see `10_paper/references.bib`).

---

## Appendix A: Study Inventory

**Table A1.** Mapping from the study names used in this article to internal identifiers. Mining tasks (T…) produced items; experiments (E…) coded and scored them. Item-id prefixes: X = S1, W = S2, V = S3, U = S4, Q = S5.

| Phase | Article name | Internal id(s) | Items / data | Role in the article | Status |
|---|---|---|---|---|---|
| I | Fuzzing pilot | E1 (+ E2 baseline labelling) | 4 SUTs; spec mutants; 161 baseline violations | Appendix B | descriptive |
| I | Code-mutant study and codebook evaluation | E5 (v1–v3) | 12 code mutants; codebook v0.5–v0.6 | Appendix B, RQ3 | pre-registered (v2, v3) |
| I | Triage benchmark, injected faults | E4 (+ E5 v3 primary items) | 28 SPEC items (E4) + 11 IMPL items (E5 v3); 22 decoys | RQ3 | pre-registered |
| I | Triage benchmark, real fixes | E6 (mining T42–T44) | 18 items, 11 repos (subset of 25 mined) | RQ3 | pre-registered |
| I | Hypothesis-forming coding | E7 exploratory set | 25 items | RQ1 origin | exploratory |
| II | S1 | E7 (mining T45, T46) | 45 items, 15 repos | RQ1 | pre-registered |
| II | S2 | T47 items; coded in E8b (blind) and E9 (miner text) | 41 items, 8 repos | RQ1, RQ2a | pre-registered |
| II | Direction-blind re-description I | E8, E8b (amendment B1) | S1 + S2 | RQ2a | pre-registered |
| II | Hybrid override | E9 Part B (Part A: Phase I items) | S1 + S2, 85 items | RQ3 | pre-registered |
| II | S3 and fallback triage | E10 (mining T48), E10 addendum | 40 items, 8 repos | RQ1, RQ3 | pre-registered |
| II | Cross-family re-coding | E11 | S1–S3, 125 items | RQ2b | pre-registered |
| II | S4 | E12 (mining T49) | 36 items, 6 repos | RQ1, RQ2b, RQ3 | pre-registered |
| III | S5 | E13 (mining T50, T50b; repository selection by metadata) | 61 items, 15 of 20 repos | RQ1, RQ2d, RQ3 | pre-registered |
| III | Cue-free direction-blind re-description II (H-blind-1/2 = H-E14-1/2) | E14 | S3–S5, 137 items | RQ2a | pre-registered |
| III | S6: TypeScript and Python, cue-free blind design | E15 (deviations ED1–ED7) | 64 items, 16 repos | RQ2d | pre-registered |
| III | Re-analysis, leakage check, selection, descriptives | journal analysis (`reanalysis.py`, `leakage_check.py`, `selection.py`, `describe_items.py`) | 223 items | RQ1, RQ2c | post hoc |
| III | Incremental validity, pooled repository bootstrap, counter-examples | `incremental.py` | 223 items | RQ1, RQ2e | post hoc |
| III | Direction-key check, package coverage, fix dates, overlap | `build_fix_meta.py`, `coverage.py`, `rev2_checks.py` | 223 items, 149 fixes | RQ2c, contamination | post hoc |
| III | Contract-specificity exploration | X_specificity | S3–S5 | Appendix C | post hoc |
| III | Human validation | HV | 120 + 10 calibration items | RQ2b | pre-registered, **pending** |
| III | Open-weight replication | OM (deviations D1: 14B/8B models; D5: H-OM-2 addendum) | 222 items | RQ2b | pre-registered |
| III | Contamination: memorisation probes and post-release split | CONTAM | 222 items (81 post-release) | RQ2b, contamination | pre-registered |
| III | Mixed-effects models | `glmm.R` (planned; degenerate), `glmm_blme.R` (penalised, fix level) | 219 items / 147 fixes (GPT kinds) | RQ1 | prepared before run; penalised model post hoc |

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
| Open-weight replication | 10 | INSUFFICIENT (both pairs); H-OM-2 FAIL |
| S6 (TypeScript, Python), cue-free | 8 | PASS (per ecosystem: INSUFFICIENT) |
| Contamination H-C4, post-release items | 10 | INSUFFICIENT (open-model kinds); PASS with GPT kinds (secondary) |

**Table A3.** Pre-registered triage tests.

| Test | Data | Minimum | Result | Verdict |
|---|---|---|---|---|
| Codebook safer than LLM (decided accuracy) | 18 real fixes | — | 0.92 / 0.85 vs 0.91 | FAIL |
| Hybrid override beats LLM | S1 + S2 | 5 discordant | 1 discordant (1 win) | INSUFFICIENT |
| Kind rule right on LLM abstentions | S3 | 8 pairs | 6/6 pairs, 3 items, 1 cluster | INSUFFICIENT |
| Fallback beats forced choice | S3 | 5 discordant | 0 wins, 8 losses | NOT_BETTER |
| Kind rule vs forced choice | S4 | 5 discordant | 0 discordant | INSUFFICIENT |
| Kind rule vs forced choice | S5 | 5 discordant | 0 vs 7; McNemar p = 0.016 | favours LLM |

## Appendix B: Fuzzing Pilot (Phase I, exploratory)

**Setup.** The pilot used four Java SUTs from the EMB benchmark (scout-api, swagger-petstore, market and cwa-verification) with OpenAPI 3.0 or Swagger 2.0 contracts of 5 to 49 operations. We injected four classes of contract faults with a mutation tool: tightening a request constraint (REQUEST_STRICT), loosening one (REQUEST_LOOSE), changing a response schema (RESPONSE_ORACLE) and changing method semantics (METHOD_SEM). We also injected code faults. Schemathesis 3.39.16 was the main fuzzer (300 s budget, at most 100 examples per operation, seeds 1–3), with full exchange logging; EvoMaster 6.2.0 in black-box mode served as a second fuzzer. A mutated operation's signal was counted as clearing the noise floor if the number of new violation fingerprints on that operation exceeded the maximum observed across unmutated baseline replicates with the same configuration; the criterion therefore becomes stricter as the number of replicates grows.

**Findings.**
- *Contract faults are often invisible to positive-only fuzzing.* Replay of recorded traffic and negative data generation expose them, but with noise. In fresh runs, a mutated operation's expected signal cleared the noise floor in 34 of 61 runs; for REQUEST_LOOSE, in only 6 of 25.
- *Code faults surface reliably.* Across 12 code mutants, 25 of 31 paired-seed runs cleared the noise floor.
- *The pattern is fuzzer-independent at the fault-class level.* In controlled cells with the same mutation set, EvoMaster detected 20/26 and Schemathesis 19/26.
- *Single-sided blame is inadequate.* Two LLM labellers (Claude, and a blind Codex labeller) labelled the 161 baseline violations of the unmodified SUTs (pooled agreement before adjudication κ 0.73). The project supervisor adjudicated disagreements; the labelling notes record this adjudication as human, but one later relabel was delegated to an LLM agent and 11 labels were applied by rule without item-level review. Of the 112 decidable ones, 30 (27%) required changes to both the contract and the code; given the mixed adjudication, this figure is indicative only.
- *The oracle is itself a source of error.* 26 of 161 baseline violations (16%) were caused by the test harness or checker, for example unsupported body formats or unenforced integer formats.

These results motivate the study (Section 1) but are not part of its confirmatory evidence.

## Appendix C: Contract Specificity (secondary, partly exploratory)

The secondary hypothesis that divergences against *generic* contract statements are repaired in the contract more often than those against *specific* ones passed in S1 (15/18 vs 11/26, p = 0.007). Over S3–S5 (post hoc, GPT coders) it was 37/43 vs 36/79 (p = 7.6 × 10⁻⁶), but the effect was unstable: significant in S3 and S4, not in S5, and reversed in S4 with Claude coders. Within deliberate divergences it shrank to 37/40 vs 30/39 (p = 0.052). Specificity therefore largely overlaps with kind. We report it as a weaker, partly redundant signal and do not use it further. Unlike kind, specificity was not reproduced by a coder who saw only the miner's proposition (κ 0.371; GENERIC 5/6 vs SPECIFIC 21/38, p = 0.20), so reading the contract added information there.

## Appendix D: Mining Funnel

**Table D1.** Mining funnel per reason-coded round: decision rows (unique candidates in parentheses where they differ) and selected reason codes, counted in decision rows. "Other" (1,532) is refactoring or renaming 677, generated or documentation-only churn 348, new feature or endpoint 183, too large to establish 135, fix-cap drops 105, test- or client-only 10, and other 74. The first round of S1 (892 candidates, 15 accepted) logged no reason codes and is not included.

| Round (sample) | Decisions (candidates) | Accepted | Both changed to new behaviour | No parent mismatch | Not contract-related | Other |
|---|---|---|---|---|---|---|
| S1, second round | 1,259 | 21 | 109 | 161 | 375 | 593 |
| S2 | 853 | 26 | 27 | 431 | 69 | 300 |
| S3 | 490 | 21 | 13 | 83 | 227 | 146 |
| S4 | 994 (949) | 24 | 13 | 87 | 649 | 221 |
| S5 | 1,007 (947) | 42 | 22 | 227 | 444 | 272 |
| **Total** | **4,603 (4,498)** | **134** | **184** | **989** | **1,764** | **1,532** |
