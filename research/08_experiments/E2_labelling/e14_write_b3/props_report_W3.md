# W3 রিপোর্ট (batch b3)

## পদ্ধতি
প্রতিটি item-এর contract ও impl আলাদাভাবে পড়েছি (শুধু নিজস্ব directory)। operation-এর spec অংশ (status code, parameter, schema, header) বের করে impl handler-এর সাথে মিলিয়েছি; সবচেয়ে সরাসরি client-observable পার্থক্যটি একটি proposition হিসেবে লিখেছি। Item-এর মধ্যে তুলনা করিনি। Python helper (`-I -B`) শুধু JSON spec পড়তে ব্যবহার করেছি।

## কঠিন item
- V32/V36/V38: তিনটির contract ও impl ফাইল একই। V32-তে error-কে 200 হিসেবে ফেরত দেওয়া (সবচেয়ে সুনির্দিষ্ট); V36 ও V38-এ error body shape (contract-এ `Errors` array, impl-এ single `Error`)। V36/V38 অনেকটা অনুমানভিত্তিক, কারণ service layer (যেমন `getContracts`) দেওয়া নেই; V36-এর confidence 1।
- V31: contract-এ শুধু 204/404; impl-এ 422/500 পথ আছে। দুর্বল পার্থক্য, confidence 1।
- V33: `SendFlowCompletedAsRedirectOrJSON` helper ফাইলে নেই, তাই JSON আচরণ আংশিক অনুমান।
- V34: `X-Registry-ArtifactType` header impl-এর দেওয়া ফাইলে সেট হতে দেখিনি; অন্য filter/ফাইলে সেট হতে পারে। confidence 1।
- U01: `ids-only` আচরণ যাচাই করা গেল না (ConnectionsParameter/RetrieveConnections ফাইলে নেই); তাই serialised extra field (processorPoolSize, trustedCertificates, lifecycle) বেছে নিয়েছি। confidence 1।
- V29: contract-এ Partition-এ `offset` নেই, impl পড়ে। 409 (subscribe-এর পর assign) যাচাই করা গেল না।

## NONE item
কোনোটিই NONE নয়।

## সীমাবদ্ধতা
- অনেক helper/superclass (generated model, router, service layer) impl ফোল্ডারে নেই; তাই কিছু আচরণ কোড থেকে অনুমান।
- Runtime যাচাই করা হয়নি।

## Boundary incident
নেই। শুধু নিজস্ব directory পড়েছি; `PROTOCOL.md` পড়িনি।
