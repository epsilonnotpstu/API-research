# props_report_W4 (W4, batch b2)

## Method
- প্রতিটি item-এর contract ও impl পড়েছি; একই ফাইল দুই দিকে থাকলে `diff` করে দেখেছি (G015, G020, G021, G022, G024, G025, G026, G028 identical ছিল, তাই contract ছিল swagger comment/OpenAPI metadata আর impl ছিল handler code)।
- OpenAPI/swagger JSON-এর path/parameter/response অংশ Python (`-I -B`) দিয়ে read-only print করেছি।
- প্রতিটি proposition-এ সবচেয়ে সরাসরি client-observable পার্থক্য বেছেছি; word count <= 45 এবং forbidden word তালিকা script দিয়ে যাচাই করেছি।

## কঠিন item
- G019 (confidence 1): impl-এ service layer নেই, তাই password policy অন্য কোথাও enforce হয় কি না যাচাই করা যায়নি। বিকল্প প্রার্থী: private_stats-এর "requires authentication"।
- G021: contract path-এ typo (`availble`) আছে, কিন্তু operation নাম অনুযায়ী `available` ধরে SQL precedence (`AND ... OR end_date IS NULL`) বেছেছি।
- G028 ও G020: একই `{maplist}` wrapper আছে; G020-তে wrapper, G028-তে undocumented 404 + wrapper উল্লেখ করেছি।
- G018: impl-এ `ANONYMOUS_OWNER_ID` (truthy ObjectId) `str()` হয়ে যায়; contract বলে null।
- G022: contract GET-এ required JSON body দেখায়, impl path param পড়ে।

## NONE item
কোনোটিই NONE নয়।

## Limitations
- G017/G026/G025-এর কিছু অংশ (যেমন G026-এর service, G025-এর auth middleware) item directory-তে নেই; framework default (FastAPI 200, trpc-openapi protect) জ্ঞান থেকে ধরেছি।
- কোনো কোড execute/compile করিনি।

## Boundary incidents
কোনো incident নেই; শুধু item directory ও TASK_WRITE.md পড়েছি (PROTOCOL.md খুলিনি)।
