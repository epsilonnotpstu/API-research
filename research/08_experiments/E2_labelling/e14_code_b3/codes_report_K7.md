# K7 codes_report (e14_code_b3)

## Method
- প্রতিটি item (U01-U04, V31-V40) শুধু নিজের contract/ ও impl/ directory থেকে পড়া হয়েছে; items-এর মধ্যে কোনো তুলনা করা হয়নি।
- Proposition-এর Y ও X প্রতিটি file-এর সঙ্গে মিলিয়ে check করা হয়েছে; সব item-এ Y আসলেই impl-এ আছে (কোনো proposition mismatch পাওয়া যায়নি)।
- divergence_kind: explicit guard/branch/mapper/serialization হলে DELIBERATE; omission, missing binding, wrong variable, header না-দেওয়া হলে ACCIDENTAL।

## কঠিন item
- V34: Response.ok(...) explicit, কিন্তু X-Registry-ArtifactType header না দেওয়াটা omission ধরে ACCIDENTAL (confidence 2)।
- V37: contract-এ explicit `get` আছে (swagger:route GET), কিন্তু বর্ণনা ও parameters POST-ধরনের; SPECIFIC দিয়েছি, confidence 2।
- V36/V38: exception mapper explicit (DELIBERATE), তবে কোন exception কোথায় throw হয় সেই service code দেওয়া নেই; contract-এর default ErrorResponse shared component, তাই GENERIC।
- U02: description/filters বাদ পড়া model-choice নাকি omission, অনিশ্চিত; ACCIDENTAL (confidence 2)।
- V39: contract-এর 200 description GET থেকে copy-paste মনে হয়, তবু explicit status হিসেবে SPECIFIC।

## Limitations
- Service layer, runtime data ও history নেই, তাই intent সম্পর্কে অনুমান আছে।
- Locator line number কিছু ক্ষেত্রে approximate range।

## Boundary incidents
- কোনো নেই। শুধু নিজের directory পড়া হয়েছে (সঙ্গে সাময়িক script scratchpad-এ)।
