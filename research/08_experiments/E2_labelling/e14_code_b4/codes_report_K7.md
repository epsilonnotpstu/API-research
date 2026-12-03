# K7 কোডিং রিপোর্ট (batch b4)

## Method
প্রতিটি item-এ proposition পড়ে শুধু ওই item-এর contract/impl ফাইল grep/sed দিয়ে যাচাই করা হয়েছে; items-এর মধ্যে তুলনা করা হয়নি। কোনো কোড execute বা compile করা হয়নি।

## Difficult items
- U06/U07: contract ও impl একই source ফাইল; projectId binding কে ACCIDENTAL ধরা হয়েছে (wrong variable name), confidence 3।
- U12: projectKey অব্যবহৃত; omission হিসেবে ACCIDENTAL (confidence 2)। Contract specificity GENERIC, কারণ route prefix class-level।
- U16: no-op delete if-guard এর ভেতরে; else branch নেই বলে ACCIDENTAL (confidence 2), যদিও ইচ্ছাকৃত idempotent delete হওয়া সম্ভব।
- U08: contract-এর "launches" টেক্সট copy-paste ভুল হলেও explicit, তাই SPECIFIC।
- U09/U10: SPECIFIC ধরা হয়েছে কারণ explicit enum / response = Token.class আছে; confidence কম (2) shared-schema প্রশ্নে।

## Limitations
শুধু প্রদত্ত ফাইল; runtime বা history নেই। Specificity বিচার কিছুটা subjective।

## Boundary incidents
কোনো নেই।
