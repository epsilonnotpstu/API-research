# K8 কোডিং রিপোর্ট (b8)

## পদ্ধতি
প্রতিটি item (Q26-Q40, Q32 ছাড়া, মোট ১৪টি) শুধু নিজের contract/ ও impl/ ডিরেক্টরি থেকে পড়া হয়েছে। Proposition-এর Y সরাসরি source-এ যাচাই করা হয়েছে, তারপর divergence_kind (DELIBERATE/ACCIDENTAL) ও contract_specificity কোড করা হয়েছে। কোনো item চালানো বা compile করা হয়নি।

## কঠিন item
- Q29: handler সব error-কে 400 বানায়; not-found branch নেই, তাই ACCIDENTAL (confidence 2)।
- Q31, Q34, Q35, Q39: contract-এর annotation copy-paste বা stale, কিন্তু operation-এ explicit; তাই SPECIFIC (confidence 2)।
- Q33: POST আসলে updateProject; else branch-এ explicit setParent(null) আছে, তাই DELIBERATE (confidence 3 নয়, impl-এর উদ্দেশ্য contract-এর বিপরীত হলেও code explicit)।
- Q37: contract-এর required:true ও নিজের prose ('only namespace required') পরস্পরবিরোধী।
- Q38, Q40: contract যথাক্রমে cap/default ও scoping নিয়ে নীরব, তাই GENERIC।

## সীমাবদ্ধতা
Runtime data বা history নেই; Q27/Q37-এ FromURLQuery-র শেষ অংশ আংশিক পড়া হয়েছে।

## Boundary incident
নেই।
