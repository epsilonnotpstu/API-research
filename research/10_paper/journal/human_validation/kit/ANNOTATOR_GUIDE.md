# Annotator guide: divergence kind in REST API contract/implementation disagreements

*(বাংলা সারাংশ শেষে আছে।)*

## Your task
Each item describes one **disagreement** between a REST service's OpenAPI contract and its implementation. You find it in `items.csv` as a one-line **proposition**:

> `<METHOD> <path>: contract says <X>; implementation does <Y>`

The item folder `Hnnn/` contains:
- `contract/`: the contract, either a spec file or annotated source;
- `impl/`: the implementation files at the same version.

There is no runtime data and no history. Judge **only** from the item's own folder. Do not look up the project online.

For each item, fill one row of your sheet (`annotator_A.csv` or `annotator_B.csv`).

### 1. `divergence_kind`: is Y produced by project code that evidently targets Y?
- **DELIBERATE.** The behaviour Y comes from code that was evidently written to produce it. Examples:
  - an explicit guard, validation or required flag;
  - an explicit status code or response construction;
  - an explicit serialization, naming or type choice;
  - an explicit branch that handles the case;
  - a declared route or handler;
  - a data-model choice of a field's type or name.
- **ACCIDENTAL.** Y is a side effect of an omission or oversight. Examples:
  - an unhandled exception, null dereference or unboxing;
  - a missing branch or missing default handling;
  - a header or content type that is not set;
  - a framework default that the code does not address;
  - an ordering error (for example, parsing before a guard);
  - a wrong variable or a reused cache.
- **UNCLEAR.** The files do not let you decide, or the proposition is wrong: Y is not what the code does.

### 2. `contract_specificity`: about the contract statement X
- **SPECIFIC.** The contract makes an explicit, dedicated statement about this behaviour, such as prose, an explicit default, an explicit status or media type, or an operation-specific constraint.
- **GENERIC.** X comes from boilerplate, generator defaults, an inherited or shared schema, or silence (for example, an undeclared operation, an absent `required`, or a schema type default).
- **UNCLEAR.**

### 3. `confidence`
1 = guess, 2 = probable, 3 = certain.

### 4. `note`
One short sentence, with the file and line you relied on.

## Rules
- **Do not judge which side is "right".** That is not part of this task.
- Work **independently**. Do not discuss items with the other annotator until both sheets are complete. The calibration items `C01`–`C10` are the exception: discuss those together first.
- **Do not use LLMs or AI assistants** for this task.
- Expect about 3–6 minutes per item, so about 8–10 hours for 120 items. Take breaks.
- When you finish, send your sheet unchanged. Do not edit it after seeing the other annotator's answers.

---
## বাংলা সারাংশ
- প্রতিটি item-এ একটি API-র contract আর code-এর মধ্যে একটি অমিল আছে।
- আপনার প্রশ্ন: code-এর আচরণ Y কি **ইচ্ছাকৃতভাবে লেখা code** থেকে আসছে (DELIBERATE), নাকি **ভুল বা বাদ পড়ার ফলে** (ACCIDENTAL)?
- নিশ্চিত না হলে UNCLEAR দিন।
- কোন দিকটা ঠিক, সেটা বিচার করবেন না।
- কোনো AI ব্যবহার করবেন না, আর অন্য annotator-এর সাথে আলোচনা করবেন না (calibration-এর ১০টি item বাদে)।

## Amendment 1 (2026-12-05): cue-free items `F01`–`F24`
- Code these **after** you finish the 120 main items. Use `annotator_A_cuefree.csv` or `annotator_B_cuefree.csv`.
- The task and the rules are exactly the same. The only difference: the proposition (in `cuefree_items.csv`) was written by a different author, who described only observable behaviour. It may be phrased differently from the main items.
- Some of these items may resemble main items from the same repository. Judge each item only from its own material.
- Disagreements are settled by joint discussion between the two annotators, after both sheets are complete. Record them in `adjudication_cuefree.csv`.

### বাংলা
- প্রথমে মূল ১২০টি item শেষ করুন। তারপর `F01`–`F24` (cuefree_items.csv) একই নিয়মে কোড করুন। শিট: `annotator_A_cuefree.csv` / `annotator_B_cuefree.csv`।
- এই item-গুলোর proposition অন্য একজন লেখক লিখেছেন, যিনি শুধু দৃশ্যমান আচরণ বর্ণনা করেছেন।
- দুজনের শিট পুরো হওয়ার পরে মতভেদ আলোচনা করে মীমাংসা করুন, আর `adjudication_cuefree.csv`-এ লিখুন।
