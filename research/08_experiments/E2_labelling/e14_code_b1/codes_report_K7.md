# K7 b1 report

## Method
প্রতিটি item-এর proposition পড়ে শুধু তার নিজস্ব contract/ ও impl/ ফাইল দেখেছি (grep/sed, read-only Python)। Y কি explicit guard/branch/constant দিয়ে তৈরি, নাকি omission-এর side effect, সেটা দেখে divergence_kind কোড করেছি; contract-এর X dedicated statement কি না দেখে contract_specificity কোড করেছি।

## Difficult items
- V06/V10: paymentProduct ignore করে hardcoded constant PAYMENT_PRODUCT_SEPA; এটি simplification হতে পারে, তাই confidence 2।
- V07: 404 mapping (KapuaEntityNotFoundException -> 404) দেওয়া ফাইলে যাচাই করা যায়নি।
- V08: addAll আছে কিন্তু clear নেই, তাই ACCIDENTAL (omission)।
- V15: POST operation-এর response block সরাসরি দেখিনি; default ErrorResponse ধরে GENERIC।
- V05: contract-এর summary (single) ও schema (list) পরস্পরবিরোধী।

## Limitations
Runtime/compile নেই; exception mapper chain সব ক্ষেত্রে পুরো যাচাই হয়নি।

## Boundary incidents
কোনো নেই।
