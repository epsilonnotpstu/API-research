# W3 b6 রিপোর্ট

## পদ্ধতি
প্রতিটি item-এর contract ও impl আলাদাভাবে পড়েছি (item-এর মধ্যে তুলনা করিনি)। operation-এর route, status code, media type, parameter ও response shape মিলিয়ে সবচেয়ে concrete discrepancy বেছে নির্দিষ্ট ফরম্যাটে proposition লিখেছি। শুধু items.csv-এর item directory পড়া হয়েছে।

## কঠিন item
- U32, U36, U33: discrepancy দুর্বল, confidence 1। U32 (অতিরিক্ত featureId path parameter), U36 (খালি ids), U33 (description UPDATE append করে)।
- Q07: contract-এ message-এর max length নেই, impl 400 দেয়; confidence 1।
- Q06, Q05, Q08, U34: confidence 2; ক্ষেত্র-নির্ভর, runtime যাচাই করা হয়নি।
- U31/U35: একই operation, দুটি আলাদা item হিসেবে আলাদাভাবে পড়েছি; ফলাফল একই (200 ও InstanceDeletedResp body বনাম payload ছাড়া response)।

## NONE item
নেই।

## সীমাবদ্ধতা
কোনো কোড চালানো হয়নি; shared helper (যেমন Ditto-এর media type check, Keycloak validator) এই directory-তে নেই, তাই কিছু আচরণ অনুমাননির্ভর।

## Boundary incident
নেই।
