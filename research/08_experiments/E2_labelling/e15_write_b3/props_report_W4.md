# props_report_W4 (Writer W4, batch b3: G029-G042)

## Method
- প্রতিটি item-এর `contract/` ও `impl/` শুধু নিজের directory থেকে পড়া হয়েছে; item-এর মধ্যে cross-compare করা হয়নি। কোনো code run/compile করা হয়নি।
- Contract (spec/annotated source) এবং impl-এর declared status code, parameter, field name, body shape, quota, filter ইত্যাদি মিলিয়ে সবচেয়ে concrete, client-observable discrepancy বেছে নেওয়া হয়েছে।

## কঠিন item
- G029, G031 (PATCH /v1/subscriptions/{id}): contract folder-এ শুধু schema file (discount/kit), service code নেই; endpoint-এর declared responses (402/403/404/409) impl-এ দেখা যায় এমন কোনো স্পষ্ট বিরোধ পাইনি। তাই NONE (confidence 1)।
- G033: discrepancy পরোক্ষ (response `id` uuidv4 বনাম sibling route-এ UUIDv7ParamDto); confidence 1।
- G037: `exclude_none` মন্তব্য বনাম route-এর সরাসরি MeResponse return; ResponseBase দেখা যায়নি, তাই confidence 1।
- G042: `@MaxLength(1000)` array-তে `each` ছাড়া প্রয়োগ; runtime ফলাফল যাচাই করা যায়নি, confidence 1।
- G030: contract path `/seasons` লেখা এবং body object; impl route `/servers` ও `req.body[0]` (array)। body shape-কে প্রধান ধরেছি।

## NONE items
G029, G031 (উপরে কারণ)।

## Limitations
- service/ORM/validator-এর সব layer impl directory-তে নেই (যেমন subscription service, ResponseBase, entry_collections)।
- G034, G036, G040, G041 ইত্যাদিতে SQL/service পাঠ করে অনুমান করা observable behaviour।

## Boundary incidents
কোনো নেই। শুধু নিজের directory ও PROTOCOL.md পড়া হয়েছে (PROTOCOL.md-র প্রথম অংশ)। কোনো credential-জাতীয় মান output-এ তোলা হয়নি।
