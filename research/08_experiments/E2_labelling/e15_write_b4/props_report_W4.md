# W4 রিপোর্ট (items G043-G056)

**পদ্ধতি:** প্রতিটি item-এর contract ও impl আলাদাভাবে পড়েছি (cross-item তুলনা নেই); সবচেয়ে সরাসরি client-observable discrepancy একটি proposition-এ লিখেছি। কোনো কোড চালানো/compile করা হয়নি।

**কঠিন item:**
- G043: contract শুধু swagger annotation; phone-কে single string ধরা হয়েছে, impl `for...of` loop করে (confidence 2)।
- G047: contract schema malformed, তাই response shape নিয়ে দুর্বল proposition (confidence 1)।
- G048: impl-এ favorites router শুধু `auth_jwt_enabled` true হলে mount হয় (default false) -> default-এ 404; router ফাইল নিজে impl-এ নেই (confidence 2)।
- G049: contract ও impl একই models ফাইল; Hill order validator (`for elem in ("C","H")`) H-কে C-এর আগে বসায়। Response-validation সূত্রে observable (confidence 2)।
- G054: `InsufficientScopeError`-এর status ফাইল impl-এ নেই; 403 অনুমান `NotPermitted` থেকে (confidence 2)।

**NONE items:** G044 (queue jobs; impl-এ service/enum ফাইল নেই, দৃশ্যমান অংশ spec-এর সাথে মেলে), G053 (catalogue stats; response fields ও zero-on-empty মেলে)।

**সীমাবদ্ধতা:** impl-এ service/repository কোড অনেক item-এ অনুপস্থিত; G046/G050-এর impl ফাইল একই হলেও প্রতিটি আলাদাভাবে judge করা হয়েছে।

**Boundary incidents:** কোনোটি নেই।
