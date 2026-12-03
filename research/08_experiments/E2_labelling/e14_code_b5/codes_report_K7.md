# K7 b5 রিপোর্ট

**পদ্ধতি:** প্রতিটি item (U20-U33) নিজের contract/impl ডিরেক্টরি থেকে grep ও পড়ে যাচাই করা হয়েছে; proposition-এর Y প্রতিটি ক্ষেত্রে ফাইলের সাথে মিলেছে, তাই কোনো UNCLEAR নেই। Item-এর মধ্যে তুলনা করা হয়নি।

**কঠিন item:**
- U21, U25: omission (field বাদ পড়া) নাকি model choice, তা অস্পষ্ট; ACCIDENTAL (confidence 2) ধরা হয়েছে।
- U27: 403-before-404 আসে HasProjectPermission-এর false return থেকে; authorization-first guard ধরে DELIBERATE (confidence 2)।
- U29: contract শুধু 200 বলে, 202 নিয়ে নীরব; GENERIC।
- U30: contract ও impl একই annotation; GENERIC (confidence 2)।
- U32: featureId parameter shared $ref copy, prose-এর সাথে অসঙ্গত; GENERIC।

**সীমাবদ্ধতা:** কোনো কোড চালানো হয়নি; 500 (U28, U30) static reasoning থেকে অনুমান।

**Boundary incident:** নেই।
