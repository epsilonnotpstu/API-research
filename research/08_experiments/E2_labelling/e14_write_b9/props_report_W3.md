# W3 b9 রিপোর্ট

## পদ্ধতি
প্রতিটি item-এর contract ও impl আলাদাভাবে পড়া হয়েছে, item-এর মধ্যে তুলনা করা হয়নি। Swagger/OpenAPI ও annotated source থেকে operation-এর parameter, response shape, status code, route ও media type impl-এর handler কোডের সাথে মিলানো হয়েছে।

## কঠিন item
- Q38, Q40, Q42: স্পষ্ট mismatch কম; confidence 1। Q40/Q42-তে path-এর parent ID impl-এ ব্যবহৃত হয় না।
- Q37: description-এ শুধু namespace required, কিন্তু parameter list-এ object ও relation required; impl-এ দুটিই optional filter।
- Q43: contract ও impl একই source ফাইল (annotation); pagination annotation বনাম DAO-এর পূর্ণ তালিকা।
- Q46: X-Original-URL required হলেও impl X-Forwarded-* থেকে URL গঠন করে; তবে status code (302/403) বেছে নেওয়া হয়েছে।
- Q47: contract route trailing slash সহ (/fs/disk/), impl-এ /fs/disk; sort আচরণ বেছে নেওয়া হয়েছে।

## NONE
- Q41: filter, field set, 404 handling ও schema সব মিলেছে; কোনো discrepancy পাইনি (confidence 2)।

## সীমাবদ্ধতা
কোনো কোড চালানো হয়নি। Q48-এ gorm struct-query-র zero-value আচরণ (enabled=false) পড়ে অনুমান করা, vendor কোড যাচাই করিনি। Q49-তে view resolver-এর content type থেকে অনুমান।

## Boundary incident
নেই।
