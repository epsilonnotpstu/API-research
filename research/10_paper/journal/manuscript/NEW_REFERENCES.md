# NEW_REFERENCES: references added for the EMSE manuscript

**How these were checked (2026-12-04).** A sub-agent confirmed each entry's existence, title, authors, venue, year and DOI through the Crossref API (arXiv API for arXiv-only entries). dblp blocked automated access; publisher pages were not opened. **What was not checked:** the *content* each citation is used for in the manuscript (one-sentence characterisations in §3) was written from the assistant's knowledge of these papers and should be checked against each abstract by the supervisor. Items marked ⚠️ need a specific check.

Existing keys from `10_paper/references.bib` reused unchanged: P001, P002, P003, P004, P006, P015, P018, P019, P032, arXiv2512_08706, arXiv2607_12101, arXiv2609_27806.

| Key | Reference | DOI / URL | Used in | Notes |
|---|---|---|---|---|
| Aghajani2019 | Aghajani, Nagy, Vega-Márquez, Linares-Vásquez, Moreno, Bavota, Lanza. Software Documentation Issues Unveiled. ICSE 2019 | 10.1109/ICSE.2019.00122 | §3.3 | |
| Ahmed2025 | Ahmed, Devanbu, Treude, Pradel. Can LLMs Replace Manual Annotation of Software Engineering Artifacts? MSR 2025 | 10.1109/MSR66628.2025.00086 | §3.5 | ⚠️ check characterisation ("model–model agreement can indicate when LLM labels are safe to use") against abstract |
| Anvik2006 | Anvik, Hiew, Murphy. Who Should Fix This Bug? ICSE 2006 | 10.1145/1134285.1134336 | §3.3 | |
| Arcuri2019 | Arcuri. RESTful API Automated Test Case Generation with EvoMaster. ACM TOSEM 2019 | 10.1145/3293455 | §1, §3.1 | |
| Baltes2026 | Baltes, Angermeir, Arora, Muñoz Barón, Chen, Böhme, Calefato, Ernst, Falessi, Fitzgerald, Fucci, He, Treude, Kalinowski, Lambiase, Russo, Lungu, Martinez Montes, Prechelt, Ralph, van Tonder, Wagner. Guidelines for Empirical Studies in Software Engineering involving Large Language Models. Empirical Software Engineering 32(2), 2026 | 10.1007/s10664-026-10922-3 (arXiv:2508.15503) | §3.5 | ⚠️ author order taken from arXiv; verify on Springer page. Characterisation ("reporting model versions, prompts, human validation") to be checked |
| Barr2015 | Barr, Harman, McMinn, Shahbaz, Yoo. The Oracle Problem in Software Testing: A Survey. IEEE TSE 41(5), 2015 | 10.1109/TSE.2014.2372785 | §1, §3.1 | |
| Corradini2022 | Corradini, Zampieri, Pasqua, Viglianisi, Dallago, Ceccato. Automated black-box testing of nominal and error scenarios in RESTful APIs. STVR 32(5), 2022 | 10.1002/stvr.1808 | §1, §3.1 | RestTestGen |
| Daniel2009 | Daniel, Jagannath, Dig, Marinov. ReAssert: Suggesting Repairs for Broken Unit Tests. ASE 2009 | 10.1109/ASE.2009.17 | §3.3 | |
| DerSimonian1986 | DerSimonian, Laird. Meta-analysis in clinical trials. Controlled Clinical Trials 7(3):177–188, 1986 | 10.1016/0197-2456(86)90046-2 | §4.5 | |
| DiLauro2021 | Di Lauro, Serbout, Pautasso. Towards Large-Scale Empirical Assessment of Web APIs Evolution. ICWE 2021 | 10.1007/978-3-030-74296-6_10 | §3.2 | ⚠️ characterisation ("how often published OpenAPI descriptions change") to be checked |
| EdDouibi2017 | Ed-douibi, Cánovas Izquierdo, Cabot. Example-Driven Web API Specification Discovery. ECMFA 2017 | 10.1007/978-3-319-61482-3_16 | §3.2 | |
| Ernst2023 | Ernst, Baldassarre. Registered reports in software engineering. Empirical Software Engineering 28(2), 2023 | 10.1007/s10664-022-10277-5 | §3.7 | |
| Gilardi2023 | Gilardi, Alizadeh, Kubli. ChatGPT outperforms crowd workers for text-annotation tasks. PNAS 120(30), 2023 | 10.1073/pnas.2305016120 | §3.5 | |
| Golchin2024 | Golchin, Surdeanu. Time Travel in LLMs: Tracing Data Contamination in Large Language Models. ICLR 2024 | https://arxiv.org/abs/2308.08493 | §3.6 | no DOI |
| Hao2013 | Hao, Lan, Zhang, Guo, Zhang. Is This a Bug or an Obsolete Test? ECOOP 2013 (LNCS) | 10.1007/978-3-642-39038-8_25 | §3.3 | author list corrected by verifier |
| HatfieldDodds2022 | Hatfield-Dodds, Dygalo. Deriving Semantics-Aware Fuzzers from Web API Schemas. ICSE-Companion 2022 | 10.1145/3510454.3528637 | §1, §3.1 | Schemathesis |
| Herzig2013 | Herzig, Just, Zeller. It's not a bug, it's a feature: how misclassification impacts bug prediction. ICSE 2013 | 10.1109/ICSE.2013.6606585 | §3.3 | |
| Higgins2002 | Higgins, Thompson. Quantifying heterogeneity in a meta-analysis. Statistics in Medicine 21(11):1539–1558, 2002 | 10.1002/sim.1186 | §4.5 | |
| Kapoor2023 | Kapoor, Narayanan. Leakage and the reproducibility crisis in machine-learning-based science. Patterns 4(9), 2023 | 10.1016/j.patter.2023.100804 | §3.6 | |
| Kim2024 | Kim, Stennett, Shah, Sinha, Orso. Leveraging Large Language Models to Improve REST API Testing. ICSE-NIER 2024 | 10.1145/3639476.3639769 | §3.1 | |
| Lamothe2021 | Lamothe, Guéhéneuc, Shang. A Systematic Review of API Evolution Literature. ACM Computing Surveys 54(8), 2021 | 10.1145/3470133 | §3.2 | venue corrected (CSUR, not TOSEM) |
| MartinLopez2021 | Martin-Lopez, Segura, Ruiz-Cortés. RESTest: Automated Black-Box Testing of RESTful Web APIs. ISSTA 2021 | 10.1145/3460319.3469082 | §1, §3.1 | ⚠️ check whether it is the tool-demo track |
| Panthaplackel2021 | Panthaplackel, Li, Gligoric, Mooney. Deep Just-In-Time Inconsistency Detection Between Comments and Source Code. AAAI 2021 | 10.1609/aaai.v35i1.16119 | §3.3 | |
| Sainz2023 | Sainz, Campos, García-Ferrero, Etxaniz, Lopez de Lacalle, Agirre. NLP Evaluation in trouble: On the Need to Measure LLM Data Contamination for each Benchmark. Findings of EMNLP 2023 | 10.18653/v1/2023.findings-emnlp.722 | §3.6 | |
| Sallou2024 | Sallou, Durieux, Panichella. Breaking the Silence: the Threats of Using LLMs in Software Engineering. ICSE-NIER 2024 | 10.1145/3639476.3639764 | §3.5 | |
| Tan2012 | Tan, Marinov, Tan, Leavens. @tComment: Testing Javadoc Comments to Detect Comment-Code Inconsistencies. ICST 2012 | 10.1109/ICST.2012.106 | §3.3 | ⚠️ the claim that it "reports whether the comment or the code was at fault" comes from Reviewer 2 (M9); verify |
| Wen2019 | Wen, Nagy, Bavota, Lanza. A Large-Scale Empirical Study on Code-Comment Inconsistencies. ICPC 2019 | 10.1109/ICPC.2019.00019 | §3.3 | |
| Wohlin2012 | Wohlin, Runeson, Höst, Ohlsson, Regnell, Wesslén. Experimentation in Software Engineering. Springer 2012 | 10.1007/978-3-642-29044-2 | §3.7, §10 | 2nd ed. 2024 exists: 10.1007/978-3-662-69306-3 |
| Zheng2023 | Zheng, Chiang, Sheng, Zhuang, Wu, Zhuang, Lin, Li, Li, Xing, Zhang, Gonzalez, Stoica. Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. NeurIPS 2023 Datasets and Benchmarks | https://arxiv.org/abs/2306.05685 | §3.5 | no DOI |
| Zhou2017 | Zhou, Gu, Chen, Huang, Panichella, Gall. Analyzing APIs Documentation and Code to Detect Directive Defects. ICSE 2017 | 10.1109/ICSE.2017.11 | §3.3 | author list corrected by verifier |

## Citations still missing (carried over from the draft)

- **FDRRestTest (ESEM 2026)**, mentioned in §3.4 without a key, as in the draft. Needs a verified reference or removal.
- **"LLM test-amplification studies"** and **practitioner drift tools** (Beeceptor, api-drift-detector) in §3.4: no reference given; the draft cited them as ⚠️ vendor pages. Decide whether to cite or drop.
- **Reviewer 2's "TOSEM study of specification/SUT discrepancies"** (draft l.26): not identified; dropped from the manuscript.

## Found but not used

- Kochhar, Le, Lo. "It's not a bug, it's a feature: does misclassification affect bug localization?" MSR 2014. 10.1145/2597073.2597105. Could pair with Herzig2013.
- Wagner, Muñoz Barón, Falessi et al. "Towards Evaluation Guidelines for Empirical Studies Involving LLMs." WSESE 2025. 10.1109/WSESE66602.2025.00011.


## Revision 3 (REFCHECK_P09, 2026-12-05)

**Characterisation checks.** `REFCHECK_P09.md` independently checked every characterisation in the manuscript. It supersedes the ⚠️ content flags above: Ahmed2025, Baltes2026, DiLauro2021, MartinLopez2021 and Tan2012 have now been checked and, where the check found a problem, rewritten (see DECISIONS, revision 3). The "Citations still missing" list above is obsolete. FDRRestTest, the drift tools and the test-amplification studies were removed from the text in revision 2 and have not been reinstated.

**Corrected details of existing entries.**
- **Baltes2026:** EMSE 32(2), article 64. Online in 2026; the issue is dated 2027 (Crossref, per REFCHECK).
- **Lamothe2021:** ACM Computing Surveys 54(8):1–36; the print issue is dated 2022.
- **Tan2012:** pp. 260–269. The DOI 10.1109/ICST.2012.106 is confirmed; the alternative .38 does not resolve.
- **P032:** pinned to arXiv 2507.16044v4. SpecFix was verified in v4 only.

**Added references.** Only entries that REFCHECK_P09 marks as verified are added here; the last column gives its verification note.

| Key | Reference | DOI / URL | Used in | Verification (REFCHECK_P09) |
|---|---|---|---|---|
| Arcuri2021 | Arcuri. Automated Black- and White-Box Testing of RESTful APIs With EvoMaster. IEEE Software 38(3):72–78, 2021 | 10.1109/MS.2020.3013820 | §1, §3.1 | Crossref-verified; source for black-box mode |
| Cochran1954 | Cochran. The Combination of Estimates from Different Experiments. Biometrics 10(1):101–129, 1954 | 10.2307/3001666 | §5.3 | Crossref-verified; origin of Q |
| DiLauro2022 | Di Lauro, Serbout, Pautasso. A Large-scale Empirical Assessment of Web API Size Evolution. Journal of Web Engineering 21(6), 2022 | 10.13052/jwe1540-9589.2167 | §3.2 | Crossref-verified; ~164K APIs; 71.3% committed once, the rest change in bursts |
| Kim2025LlamaRestTest | Kim, Sinha, Orso. LlamaRestTest: Effective REST API Testing with Small Language Models. Proc. ACM Softw. Eng. 2(FSE):465–488, 2025 | 10.1145/3715737 | §3.1 | Crossref |
| Kim2025AutoRestTest | Kim, Stennett, Sinha, Orso. A Multi-Agent Approach for REST API Testing with Semantic Graphs and LLM-Driven Inputs. ICSE 2025, 1409–1421 | 10.1109/ICSE55347.2025.00179 | §3.1 | Crossref |
| Huynh2025RBCTest | Huynh, Le, Nguyen, Nguyen, Nguyen, Nguyen. RBCTest: Leveraging LLMs to Mine and Verify Oracles of API Response Bodies for RESTful API Testing. ICSE 2026 (per the arXiv comment) | https://arxiv.org/abs/2504.17287 | §3.4 | arXiv page read; 46 spec-vs-response mismatches in 19 APIs; no side attribution |
| Zhang2025LogiAgent | Zhang et al. LogiAgent: Automated Logical Testing for REST Systems with LLM-Based Multi-Agents | https://arxiv.org/abs/2503.15079 | §3.4 | arXiv; source of RESTifAI's Bug/Enhancement/Invalid scheme |
| Deng2025LRASGen | Deng, Huang, Zhang, Cui, Towey, Wang. LRASGen: LLM-based RESTful API Specification Generation. ACM TOSEM, 2025 | 10.1145/3810241 (arXiv:2504.16833) | §3.2 | DOI taken from arXiv |
| Rong2025 | Rong, Yu, Liu, Tan, Zhang, Shen, Hu. Code Comment Inconsistency Detection and Rectification Using a Large Language Model. ICSE 2025, 1832–1843 | 10.1109/ICSE55347.2025.00035 | §3.3 | Crossref; "rectification" chooses a side (the comment) |
| Bavaresco2025 | Bavaresco et al. LLMs instead of Human Judges? A Large Scale Empirical Study across 20 NLP Evaluation Tasks. ACL 2025 (Short), 238–255 | 10.18653/v1/2025.acl-short.20 | §3.5 | Crossref; agreement varies by task, so labels must be validated against task-specific human labels |

**Verified but not used** (length limit): RESTSpecIT (arXiv:2402.05102), DocPrism (10.1145/3832248), OOPS (10.1016/j.jss.2026.112914), Colavito et al. MSR 2024 (10.1145/3643991.3644903), Wang et al. CHI 2024 (10.1145/3613904.3641960), Bardakci et al. IEEE Software 2025, Schäfer et al. TSE 2024, FDRRestTest (10.4230/LIPIcs.ESEM.2026.20), and the Beeceptor and Specmatic pages.

**Not verified, so not used:** Mantel & Haenszel 1959; Haldane 1956; Ed-douibi et al. EDOC 2018.

**Removed key:** P015, whose §3.1 sentence was cut in revision 2.
