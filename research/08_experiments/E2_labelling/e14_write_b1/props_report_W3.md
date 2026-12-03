# W3 b1 report (Bengali, technical terms in English)

## Method
প্রতিটি item-এর contract ও impl আলাদাভাবে পড়েছি (শুধু নিজের item directory)। operation-এর contract (responses, parameters, schema) এর সাথে handler code-এর observable আচরণ মিলিয়ে সবচেয়ে concrete discrepancy একটি proposition-এ লিখেছি। কোনো code run/compile করিনি।

## Difficult items
- V06/V10: দুটোতেই payment-product path parameter ব্যবহার না করে constant sepa-credit-transfers পাঠানো হয়; confidence 2 (runtime পর্যবেক্ষণ নেই)।
- V08: "Each call replaces" বনাম topicSubscriptions.addAll; confidence 2।
- V13, V14: V14-এর 500 নির্ভর করে IllegalArgumentException generic Exception handler-এ যাওয়ার উপর (GlobalExceptionHandler-এ আলাদা handler দেখিনি)।
- V07: 404 contract-এ নেই; exception-to-404 mapping এই directory-তে দেখা যায়নি, অন্য অংশের contract-এর entityNotFound থেকে অনুমান।

## NONE items
- V02: GET single DeviceEvent; contract (200/401/403/404/500) ও impl মিলে গেছে।
- V04: POST /admin/recovery/code; 201, 400, 404 ও body fields মিলে গেছে।

## Limitations
Line locators আনুমানিক ঠিক; V06/V10-এ controller-এ paymentProduct argument অব্যবহৃত। কোনো runtime data নেই।

## Boundary incidents
কোনো নেই। শুধু TASK_WRITE.md ও item directory পড়েছি; PROTOCOL.md পড়িনি।
