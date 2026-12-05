# K10 code-structure coding report (batch b4)

## Method
- প্রতিটি item (G047-G061, G053 বাদ) শুধু নিজের `contract/` ও `impl/` directory থেকে পড়া হয়েছে; items এর মধ্যে তুলনা করা হয়নি।
- Proposition-এর Y প্রথমে impl কোডে যাচাই করা হয়েছে, তারপর `divergence_kind` (explicit guard/status/branch = DELIBERATE, omission/ordering/stub = ACCIDENTAL) এবং contract X-এর `contract_specificity` কোড করা হয়েছে।

## Difficult items
- G049: Hill-order validator-এ C এবং H দুটোই front-এ insert করায় H আগে আসে; ordering bug হিসেবে ACCIDENTAL (confidence 3)।
- G051: `!value` guard explicit, কিন্তু false-কে "missing" ধরা oversight; ACCIDENTAL, confidence 2।
- G057: `logo_file` পড়া explicit naming choice, তাই DELIBERATE, কিন্তু আসলে contract drift-এর মতো দেখায়; confidence 2।
- G058: `return null!` stub; unimplemented omission হিসেবে ACCIDENTAL, তবে framework-skeleton intent সম্ভব; confidence 2।
- G052/G060: contract-এর `protect: true` / `.optional()` boilerplate, তাই GENERIC।
- G050: একই contract file-এ দুটি পরস্পরবিরোধী auth statement আছে; per-operation docstring ধরে SPECIFIC।
- G047: 200 schema block syntactically malformed, তবু dedicated description থাকায় SPECIFIC (confidence 2)।

## Limitations
- কোনো runtime বা history নেই; GENERIC/SPECIFIC সীমারেখা কিছু ক্ষেত্রে বিচারসাপেক্ষ।
- Item list-এ G053 নেই (items.csv-তে নেই), তাই ১৪টি row।

## Boundary incidents
- নেই। শুধু TASK_CODE.md, items.csv, item directories এবং PROTOCOL.md (head) পড়া হয়েছে। প্রথম grep/find সব explicit item path সহ। Credential-like lines redacted ছিল, output-এ আনা হয়নি।
