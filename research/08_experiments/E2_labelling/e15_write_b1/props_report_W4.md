# props_report_W4 (W4, batch b1)

## Method
প্রতিটি item-এর `contract/` ও `impl/` ফাইল পড়া হয়েছে (শুধু নিজ item-এর directory)। Operation-এর route, status code, media type, request/response shape মিলিয়ে সবচেয়ে concrete discrepancy একটি proposition-এ লেখা হয়েছে। Search সব সময় explicit item path দিয়ে করা হয়েছে।

## কঠিন item
- G002 ও G014: contract ও impl একই source file; discrepancy এসেছে route ordering থেকে (`/{lead_id}/assign` ও `GET /{lead_id}` আগে declared, তাই `/bulk/assign` ও `/export` ভুল handler-এ যায়)।
- G003, G007, G009: discrepancy সূক্ষ্ম, confidence 1 (service/DTO-র অংশ আংশিক দেখা যায়)।
- G004: favorites router file দেওয়া নেই; `main.py`-র JWT flag-gated registration থেকে অনুমান (confidence 2)।
- G005: extra `status` array (contract DTO-তে নেই); service layer দেওয়া নেই, তাই confidence 2।

## NONE
- G006 (GET /capabilities): contract ও impl একই file, কোনো observable divergence পাইনি। Confidence 2।

## Limitations
- G002/G006/G014-এ contract = impl একই file, তাই "contract" মূলত docstring/description।
- অনেক service/repository ফাইল impl-এ নেই; প্রস্তাবগুলো শুধু দেওয়া ফাইল থেকে।

## Boundary incidents
নেই। শুধু item directory ও PROTOCOL.md পড়া হয়েছে (PROTOCOL.md শুরুর অংশ); কোনো key/ বা codes_/match_/props_ ফাইল খোলা হয়নি। Scratch script scratchpad-এ ছিল।
