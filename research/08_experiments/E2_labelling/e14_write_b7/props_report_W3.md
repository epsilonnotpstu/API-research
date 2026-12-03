# W3 b7 রিপোর্ট (Q09-Q22)

## পদ্ধতি
প্রতিটি item-এর contract ও impl আলাদাভাবে পড়া হয়েছে (cross-item তুলনা নেই)। operation-এর contract অংশ (spec/annotation) বের করে impl handler-এর সাথে status code, parameter, response shape, header মিলিয়ে সবচেয়ে concrete client-observable পার্থক্য একটি proposition হিসেবে লেখা হয়েছে। locator সহ props_W3.csv-এ 14 row।

## কঠিন item
- Q15: enricher filter সরাসরি দেখা যায়, কিন্তু builder-এর enabled মান অন্য ফাইলে; confidence 1।
- Q17: contract ও impl-এর BomResource.java একই ফাইল; পার্থক্য দেখা যায় ScanUploadProcessingTask-এর parser-এ।
- Q16: kstorage.Delete-এর সফল status impl-এ দেখা যায়নি; তাই 404 (unknown flavor) নেওয়া হয়েছে।
- Q10, Q11, Q20: contract-এ নথিবদ্ধ নয় এমন status/content-type।
- Q14: contract ও impl একই ফাইল; পার্থক্য QueryManager-এর suppressed গণনায়।

## NONE
কোনো item NONE নয়।

## সীমাবদ্ধতা
Q12/Q15-এ আংশিক impl ফাইল পাওয়া গেছে; যেসব helper (preload, builders, kstorage handler) দেওয়া ছিল না সেগুলোর আচরণ অনুমান করা হয়নি। Q09 ও Q22-এ contract-এর অনুপস্থিত অংশ (parameter / GET method) ভিত্তি।

## Boundary incident
নেই। শুধু item path ও TASK_WRITE.md পড়া হয়েছে (PROTOCOL.md পড়া হয়নি)।
