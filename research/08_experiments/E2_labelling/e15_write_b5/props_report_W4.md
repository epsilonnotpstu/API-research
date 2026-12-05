# W4 props report (G057-G064)

## Method
প্রতিটি item-এর নিজস্ব `contract/` ও `impl/` directory পড়া হয়েছে (cross-item তুলনা নেই)। Operation-এর handler, request schema ও response/status code মিলিয়ে সবচেয়ে concrete client-observable discrepancy বেছে একটি proposition লেখা হয়েছে। শুধু read-only Python/grep ব্যবহার, কোনো execution নেই।

## Difficult items
- G062 (confidence 1): contract হলো OpenAPI generator code; impl-এর বহু আচরণ (204, 413, Accept negotiation) থেকে 204 বেছে নেওয়া হয়েছে। অন্য প্রার্থী: width/height range বনাম 413।
- G064 (confidence 1): contract dir-এ শুধু DTO আছে; `metadata!` declared কিন্তু validator-এ Optional। বিকল্প প্রার্থী: duplicate হলে status 200 (contract-এ status বর্ণনা নেই বলে বাদ)।
- G061, G060 (confidence 2): G061-এ 409 lock response contract-এ নেই; G060-এ শুধু listPublicId পাঠালে 500।
- G059: duplicate হলে 200 (contract-এ শুধু 201)। DTO-তে আরও required field আছে যা contract-এ নেই, কিন্তু status code বেশি সরাসরি observable।
- G058: impl stub body ফেরত দেয় (empty value), contract 201 + IShoppingSale.ICreate বলে।

## NONE items
কোনোটি নয়।

## Limitations
Runtime যাচাই নেই; G061-এর 409 path `for_update` lock-এর উপর নির্ভর করে। G057-এ শুধু `logo`/`logo_file` নাম পার্থক্য নেওয়া হয়েছে (আরও পার্থক্য: team_id required, public_team undocumented)। Wording rule অনুযায়ী banned শব্দ এড়ানো হয়েছে।

## Boundary incidents
কোনো নেই। শুধু নিজের directory ও PROTOCOL.md পড়া হয়েছে (PROTOCOL.md পড়া হয়েছে head দিয়ে)।
