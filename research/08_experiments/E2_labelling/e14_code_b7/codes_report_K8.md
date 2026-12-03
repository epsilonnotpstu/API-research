# K8 কোডার রিপোর্ট (b7)

**Method:** প্রতিটি item (Q12-Q25) আলাদাভাবে পড়েছি: proposition যাচাই করে impl-এর নির্দিষ্ট code path এবং contract-এর অংশ দেখেছি। কোনো code চালানো বা compile করা হয়নি; শুধু read-only grep/sed/Python।

**Difficult items:**
- Q12/Q23: evalResult schema একাধিক endpoint-এ shared, তাই GENERIC ধরা হয়েছে (confidence 2)।
- Q13: required:true সম্ভবত generator default (non-pointer int), তাই GENERIC।
- Q14: includeSuppressed=true explicit, কিন্তু intent অনিশ্চিত।
- Q19: condition explicit কিন্তু doc-এর বিপরীত; DELIBERATE ধরেছি (confidence 2)।
- Q25: default branch-এ none/lastmod আলাদা case নেই; ACCIDENTAL (borderline)।
- Q21/Q16/Q22: contract-এর বিবৃতি explicit হওয়ায় SPECIFIC, যদিও copy-paste সন্দেহ আছে।

**Limitations:** runtime data/version history নেই; Q18-এর Q12 থেকে আলাদা eval.go শুধু ওই item-এর মধ্যেই ব্যবহার করেছি (Q12 ও Q23 বাইট-একই, সেটা cmp দিয়ে দেখেছি, এটি item-এর মধ্যে তুলনা নয়, তবে সতর্কতা হিসেবে উল্লেখ করা হলো)।

**Boundary incidents:** নেই।
