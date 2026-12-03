# K8 b5 রিপোর্ট

## Method
প্রতিটি item (U20-U33) শুধু নিজের contract/ ও impl/ directory থেকে পড়া হয়েছে; targeted grep ও sed শুধু explicit item path-এ চালানো হয়েছে। প্রথমে proposition-এর Y ফাইলে যাচাই করা হয়েছে, তারপর divergence_kind ও contract_specificity code করা হয়েছে।

## Difficult items
- U26/U31: Harbor handler payload set করে না; deliberate নাকি omission তা generated code ছাড়া নিশ্চিত নয়, তাই ACCIDENTAL, confidence 2।
- U27: authorization guard আগে চলা Harbor-এর explicit pattern, তাই DELIBERATE; contract-এর 404 shared $ref, তাই GENERIC।
- U32/U33/U30: contract specificity borderline (shared parameter reuse, one-line summary, route string)।
- U22: contract-এর silence ধরে GENERIC।

## Limitations
কোনো runtime data বা generated code (go-swagger) নেই; কোনো কিছু compile/execute করা হয়নি। সব proposition ফাইলের সাথে মিলেছে, কোনোটি UNCLEAR হয়নি।

## Boundary incidents
নেই।
