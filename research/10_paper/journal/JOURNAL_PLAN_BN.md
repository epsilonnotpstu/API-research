# R1 থেকে journal paper: review, প্রমাণ আর কাজের পরিকল্পনা

Claude, ২০২৬-১২-০৩। দুটি স্বাধীন review-এর ভিত্তিতে লেখা:
- `REVIEW_1_claude.md`: আমার review;
- `REVIEW_2_independent.md`: আলাদা context-এ চালানো একটি Claude Opus reviewer-এর review। এতে ১১টি major আর ৩২টি minor আপত্তি আছে।

## ১. লক্ষ্য journal: **Empirical Software Engineering (EMSE), Springer**
- **কেন EMSE:**
  - Springer-এর software engineering journal-গুলোর মধ্যে EMSE শীর্ষে (Q1)।
  - R1 হুবহু EMSE-এর ধরনের কাজ: বাস্তব data, pre-registration, replication package।
  - Reviewer 2-ও প্রথম পছন্দ হিসেবে EMSE বলেছে।
- **Template:** Springer **svjour3** LaTeX class। এটা EMSE-এর নিজস্ব FAQ থেকে নিশ্চিত করা।
- **Journal-First:** EMSE-এর paper ICSE, FSE, ASE-এর মতো conference-এর Journal-First track-এ উপস্থাপন করা যায়। এটা Springer-এর নোটিস থেকে নিশ্চিত।
- **এখনো যাচাই হয়নি:** review model (single বা double-anonymous), দৈর্ঘ্যের সীমা, open-science আর AI-disclosure নিয়ম, conference version থেকে বাড়ানো paper-এর নিয়ম। Springer-এর submission-guidelines পাতাটা login চায়, তাই আপনি browser-এ দেখে নিন: link.springer.com/journal/10664/submission-guidelines।
- ⚠️ অনুমান: EMSE-এর paper সাধারণত ৩০–৫০ পৃষ্ঠার হয়, আর open science (data availability) জোর দিয়ে উৎসাহিত করে।
- **ISSTA প্রসঙ্গ:**
  - একই কাজ একসাথে দুই জায়গায় জমা দেওয়া যায় না।
  - আমার পরামর্শ: ISSTA বাদ দিয়ে সরাসরি EMSE-এ যাওয়া, নিচের কাজগুলো সহ।
  - বিকল্প পথ: আগে conference, পরে কমপক্ষে ~৩০% নতুন কাজ যোগ করে journal version (⚠️ সাধারণ নিয়ম, যাচাই করতে হবে)।
- **পরের বিকল্প journal:** TOSEM (ACM), TSE (IEEE), তারপর IST বা JSS (Elsevier)।

## ২. দুই review-এর মূল আপত্তি (একমত হওয়া অংশগুলো)
এখনকার রায়: EMSE-এ **major revision**, TOSEM বা TSE-এ reject-and-resubmit পর্যায়।

| # | আপত্তি | কেন গুরুত্বপূর্ণ |
|---|---|---|
| A | **মানুষের দেওয়া ground truth নেই।** সব kind label LLM-এর দেওয়া। | Journal এটা ছাড়া মূল দাবি মানবে না। |
| B | **Leakage।** Proposition লিখেছে direction জানা miner। ACCIDENTAL proposition-এ কারণ-বাচক শব্দ বেশি। E8b-এর direction-blind যাচাই শুধু E7 আর T47-এ হয়েছে। | "Kind" হয়তো লেখার ধরন থেকেই চলে আসছে। |
| C | **Selection bias।** ১৮৪টি "BOTH changed" candidate বাদ গেছে, ১,৩০০-র বেশি deferred হয়েছে, অথচ pilot-এ ২৭% defect-এ দুই দিকই বদলাতে হয়েছিল। | ফল কতটা সাধারণ, তা অজানা। |
| D | **Statistics:** clustering মূল analysis-এ নেই; একই item-এর নমুনা আলাদা আলাদা প্রমাণ হিসেবে গোনা হয়েছে; অনেক cell-এ শূন্য। | p-মান আর OR অতিরঞ্জিত মনে হতে পারে। |
| E | **ব্যবহারিক মূল্য।** Kind rule একটি forced-choice LLM-এর কাছে হেরেছে; tool-এর পরিস্থিতিতে (fuzzer-এর পাওয়া failure) কোনো যাচাই নেই। | "Tool-গুলোর kind দেখানো উচিত", এই দাবির কোনো প্রমাণ নেই। |
| F | **Reproducibility।** Closed model, version pin করা নেই, প্রতিটি role মাত্র একবার চালানো। Memorisation (contamination) যাচাই হয়নি। | — |
| G | **উপস্থাপনা।** E1–E13 আর T42–T50 মিলে ল্যাব-নোটবুকের মতো লেখা; related work দুর্বল; RQ1 আর RQ2 পাতলা। | — |

## ৩. আজ যা হয়ে গেছে (সব commit করা, push হয়েছে)
1. **নতুন statistics (post-hoc, এভাবেই চিহ্নিত)** → `analysis/reanalysis_output.txt`
   - পাঁচটি আলাদা নমুনায় (২২৩টি item, ৩৬টি repo, ১৪৯টি fix):
     - random-effects pooled **OR ৪০ [১৫, ১০৯]** GPT kind দিয়ে, **৯৮ [২৯, ৩২৮]** Claude kind দিয়ে;
     - **I² = ০%**, অর্থাৎ নমুনাগুলোর মধ্যে কোনো বিভিন্নতা নেই।
   - Repository-cluster bootstrap-এ risk difference **০.৭৩ [০.৬২, ০.৮৩]**।
   - **Trivial baseline ব্যর্থ:** "proposition-এ 500 বা exception-এর উল্লেখ আছে" নিয়মের macro-F1 **০.৪২**, kind rule-এর ০.৮৪। এরকম উল্লেখ নেই এমন item-এও association টিকে থাকে (OR ৪৯)।
   - এটা আপত্তি D-এর প্রথম উত্তর। পুরো mixed-effects model চালানোর জন্য `analysis/glmm.R` (R, lme4) তৈরি।
2. **Leakage মাপা** → `analysis/leakage_check_output.txt`
   - কারণ-বাচক শব্দ: ACCIDENTAL-এ ৫৯%, DELIBERATE-এ ২৩%, তাই আপত্তি B সত্যি।
   - তার উপর IMPL item-এ এমন শব্দ ৪৮%, SPEC-এ ২৭%। Direction জানা miner হয়তো direction-ও লেখায় ফাঁস করেছে।
   - তবু এমন শব্দ নেই এমন item-এ association শক্ত: OR ২৮ [৯, ৯৪]।
   - সিদ্ধান্ত: সব নমুনায় direction-blind proposition দিয়ে নতুন coding লাগবে (নিচে WP2)।
3. **Human validation kit** (pre-registered, freeze করা) → `human_validation/`
   - ১২০টি item আর ১০টি calibration item, annotator guide, sheet আর scorer।
   - Zip ফাইল: `R1_annotation_kit.zip` (Shared Data-তেও আছে)।
4. **Open-weight LLM replication** (pre-registered, freeze করা) → `open_models/`
   - Qwen বা Llama দিয়ে faculty GPU PC-তে চলবে। চালানোর নিয়ম `FACULTY_PC_RUNBOOK_BN.md`-এ।

5. **WP2 শেষ (E14, ২০২৬-১২-০৩)** → `08_experiments/E14_blindall/E14_RESULTS.md`
   - E10, E12, E13-এর ১৩৭টি item-এ direction-blind, cue-free proposition দিয়ে নতুন blind coding।
   - **H-E14-1 PASS:** P(SPEC | DELIBERATE) ৩৭/৪৮ বনাম P(SPEC | ACCIDENTAL) ৩/২৬, p = ৪.৪e-০৮, cluster-bootstrap RD [০.৩৭, ০.৮৭]।
   - **H-E14-2 PASS:** banned-cue মাত্র ৩.৮%।
   - সব sensitivity analysis PASS। নতুন kind আর পুরোনো GPT kind-এর κ ০.৮৫।
   - Post-hoc negative control: যেখানে blind writer অন্য একটি divergence বর্ণনা করেছে, সেখানে কোনো association নেই (p = ০.৯০)।
   - ফলে আপত্তি B-এর উত্তর এখন সব confirmatory নমুনায় আছে।

6. **২০২৬-১২-০৪/০৫ (claude-pstu-র সাথে যৌথ কাজ):**
   - **WP3 GLMM:** Colab-এ চালানো হয়েছে। Plan করা model ভেঙে পড়েছে, কারণ direction fix-স্তরের বৈশিষ্ট্য।
     - Post-hoc penalised fix-level model: OR ১০৪ [২২, ৪৮৬] (GPT kind), ১৯১ [৩৫, ১০৩৫] (Claude kind)।
     - বিস্তারিত: `analysis/GLMM_NOTE.md`।
   - **WP4 open model:** Colab T4-এ চলছে (qwen2.5:14b আর llama3.1:8b; deviation D1)।
     - Contamination check-এর plan আগেই freeze করা: `open_models/CONTAM_PLAN.md`।
   - **WP9:** manuscript v1 তৈরি (`manuscript/R1_emse.md`, ~১৪.৭ হাজার শব্দ)।
     - একটি স্বাধীন audit হয়েছে (`AUDIT_P03.md`), সেই অনুযায়ী revision চলছে।
     - ⚠️ Audit একটা ভুল ধরেছে: ১৮৪টি "BOTH_CHANGED" candidate আসলে `BOTH_CHANGED_TO_NEW_BEHAVIOUR`। মানে দুই দিকই নতুন আচরণ নিয়েছে, পুরোনো mismatch মেরামত হয়নি। তাই আপত্তি C-এর বর্ণনা নতুন করে লিখতে হবে।
   - **WP7:** plan আর script-এর খসড়া চলছে (`08_experiments/E15_ecosystems/`)।

## ৪. কাজের পরিকল্পনা (work packages; মূল্য আর পরিশ্রম অনুযায়ী সাজানো)

| WP | কাজ | কোন আপত্তির উত্তর | কে বা কী লাগবে | আনুমানিক সময় |
|---|---|---|---|---|
| **WP1** | **Human validation:** দুজন annotator ১২০টি item code করবেন। চাইলে Reviewer 2-এর পরামর্শে তৃতীয় annotator রেখে ১৫০টি পর্যন্ত বাড়ানো যায়। | A | দুজন সহকর্মী বা ছাত্র (প্রত্যেকে ~১০ ঘণ্টা)। Kit তৈরি। | ২ সপ্তাহ |
| **WP2** | **সব নমুনায় leakage control:** E10, E12, E13-এর ১৩৭টি item-এর জন্য direction না জেনে নতুন proposition লেখানো (E8b-এর পদ্ধতিতে)। শুধু দৃশ্যমান আচরণ লেখার নিয়ম থাকবে, কারণ-বাচক শব্দ চলবে না। তারপর নতুন blind coding। | B | GPU PC-তে open model, অথবা Claude subagent। আমি plan আর script বানিয়ে দেব। | ১ সপ্তাহ |
| **WP3** | **Mixed-effects model + meta-analysis:** মূল analysis হিসেবে; সঙ্গে mechanical baseline আর kind + specificity যৌথ model। | D | R (GPU লাগবে না) | ২–৩ দিন |
| **WP4** | **Open-weight replication + contamination check:** model কি repo বা fix মুখস্থ রেখেছে? যেমন fix commit message আন্দাজ করতে বলা। | F | GPU PC (≥ ২৪ GB VRAM) | ৩–৫ দিন |
| **WP5** | **Selection-এর হিসাব:** বাদ পড়া BOTH আর deferred candidate-এর বিশ্লেষণ, miner-এর confidence-এর পক্ষপাত, আর random (cue ছাড়া) নমুনায় কোন direction কত হয় তার অনুমান। | C | CPU, mining log ব্যবহার করে | ১ সপ্তাহ |
| **WP6** | **End-to-end replay:** ৩০–৫০টি fix-এর parent version Docker-এ build করে Schemathesis বা EvoMaster চালানো। দেখা হবে divergence ধরা পড়ে কিনা, আর runtime evidence থেকে kind আর direction অনুমান করা যায় কিনা। | E | GPU PC বা শক্তিশালী CPU, Docker | ২–৪ সপ্তাহ |
| **WP7** | **নতুন ecosystem:** TypeScript (NestJS) আর Python (FastAPI) থেকে ~১০০টি item, একই frozen protocol-এ। | C, generalisation | CPU mining, GPU coding | ২ সপ্তাহ |
| **WP8** | **Developer survey (ঐচ্ছিক):** নমুনার fix-গুলোর maintainer-দের জিজ্ঞেস করা, কেন তারা spec বা code বদলেছিলেন। | A, E | Ethics অনুমোদন | ৪+ সপ্তাহ |
| **WP9** | **Journal-মানের লেখা:** তিন phase-এর নকশা (exploratory → confirmatory → generalisation), একটি overview figure, ID-গুলো appendix-এ, শক্তিশালী related work, ১২–১৫ হাজার শব্দ, svjour3। | G | আমি বা Claude | ১–২ সপ্তাহ |

**অগ্রাধিকার:**
- **অবশ্যই করতে হবে:** WP1, WP2, WP3, WP9। এগুলো ছাড়া EMSE-এ reject-এর ঝুঁকি বেশি।
- **খুব কাজে লাগবে:** WP4, WP5।
- **paper-কে আলাদা উচ্চতায় নেবে:** WP6, WP7।

## ৫. এখনই আপনার করণীয়
1. দুজন annotator ঠিক করে `R1_annotation_kit.zip` পাঠান।
2. Faculty PC-তে `FACULTY_PC_RUNBOOK_BN.md`-এর ধাপ ১ (open model) আর ধাপ ২ (R glmm) চালান।
3. EMSE-এর submission guidelines browser-এ দেখে review model আর দৈর্ঘ্যের নিয়ম আমাকে জানান।
4. পরের session-এ আমি করব: WP2-এর plan, WP5-এর বিশ্লেষণ, আর WP9-এর paper পুনর্গঠন শুরু।
