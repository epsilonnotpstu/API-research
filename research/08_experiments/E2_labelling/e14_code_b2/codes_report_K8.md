# K8 b2 কোডিং রিপোর্ট

## Method
প্রতিটি item (V17-V30) শুধু নিজের `contract/` ও `impl/` থেকে পড়া হয়েছে; items.csv-এর proposition আগে verify করা হয়েছে (সব Y impl-এ মিলেছে)। divergence_kind ঠিক করা হয়েছে code-এ explicit guard/branch/annotation আছে কি না দেখে; contract_specificity ঠিক করা হয়েছে operation-specific statement নাকি shared/generator boilerplate তা দেখে।

## Difficult items
- V27: getLoginFlow-এ session check নেই (missing branch) বলে ACCIDENTAL, তবে session check হয়তো অন্য handler-এ থাকতে পারে; confidence 2।
- V28: defaultValue="desc" explicit, তাই DELIBERATE; typo-র সম্ভাবনা আছে, confidence 2।
- V25: 404 mapper-এ explicit, কিন্তু service-এর throw site দেওয়া নেই।
- V20/V22/V19: contract-এর response list "only" কি না — Strimzi-র operation-specific description থাকায় SPECIFIC, Kapua-র shared refs থাকায় GENERIC।
- V21: contract-এর "Authorization in query" generator struct stub থেকে এসেছে, তাই GENERIC।

## Limitations
কোনো runtime data বা history নেই; service-layer (V25) অনুপস্থিত। কোনো code চালানো হয়নি।

## Boundary incidents
নেই।
