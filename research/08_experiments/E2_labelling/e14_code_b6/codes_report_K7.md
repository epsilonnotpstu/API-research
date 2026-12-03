# K7 কোডিং রিপোর্ট (batch b6)

**পদ্ধতি:** প্রতিটি item-এর contract ও impl আলাদাভাবে পড়া হয়েছে; শুধু নিজ item directory ব্যবহার করা হয়েছে। proposition-এর Y impl-এ যাচাই করা হয়েছে; কোড Y-কে evidently target করলে DELIBERATE, omission/side effect হলে ACCIDENTAL।

**কঠিন item:**
- U35: NewDeleteInstanceOK() explicit, কিন্তু payload না থাকা omission ধরে ACCIDENTAL (confidence 2)।
- Q06: MapStruct `ignore=true` (TODO সহ) explicit, তাই DELIBERATE; contract shared schema হওয়ায় GENERIC।
- Q08: assetManager.deleteAsset-এর ভেতরের কোড দেওয়া নেই; contextId ব্যবহার না হওয়া থেকে সিদ্ধান্ত।
- Q09: REST handler দেওয়া নেই, শুধু FromURLQuery ও gRPC handler; তাই confidence 2।
- Q02, Q04, Q10, Q11: contract-এর response তালিকা specific/generic ভাগ করা ব্যক্তিনির্ভর (judgement call)।

**সীমাবদ্ধতা:** runtime data নেই; কোড execute করা হয়নি।

**Boundary incident:** নেই।
