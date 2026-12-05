# codes_report_K10 (coder K10, batch b3)

## Method
প্রতিটি item (G032-G046, G044 বাদে) শুধু নিজস্ব directory থেকে পড়া হয়েছে; items.csv ও PROTOCOL.md ছাড়া কিছু খোলা হয়নি। প্রতিটি proposition মূল ফাইলের সাথে মিলিয়ে নেওয়া হয়েছে (সবকটি Y নিশ্চিত হয়েছে, কোনোটিতে UNCLEAR লাগেনি)। শুধু grep/sed/cat ও নিজস্ব Python helper ব্যবহার করা হয়েছে, নির্দিষ্ট item path দিয়ে।

## Difficult items
- G036: JOIN ও 404 দুটোই explicit code, কিন্তু inner JOIN সম্ভবত oversight; confidence 1, DELIBERATE।
- G039: `$invitecode` সম্ভবত swagger-autogen-এর `$` required marker leak; তাই contract GENERIC।
- G043 / G045 / G036: contract ও impl ফাইল হুবহু এক (annotated source); contract_specificity শুধু annotation থেকে বিচার করা হয়েছে।
- G046: module docstring ("JWT only") ও operation docstring ("JWT Bearer or API key") পরস্পরবিরোধী; operation-specific বক্তব্যকে SPECIFIC ধরা হয়েছে।
- G038/G043: একই endpoint, ভিন্ন ভিন্ন proposition; G043-এর contract-এ placeholder schema থাকায় GENERIC (confidence 2)।

## Limitations
কোনো runtime data বা history নেই; ACCIDENTAL/DELIBERATE রায় code-structure থেকে অনুমান। কোনটি ঠিক/ভুল (spec বনাম impl) বিচার করা হয়নি।

## Boundary incidents
কোনো নেই। প্রথম shell-এর `X*` glob ব্যর্থ হয়েছিল (item নাম G-prefixed), কিছু পড়া হয়নি।
