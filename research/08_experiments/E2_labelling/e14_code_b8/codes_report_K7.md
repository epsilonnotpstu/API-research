# K7 কোডিং রিপোর্ট (batch b8)

## Method
প্রতিটি item (Q26-Q31, Q33-Q40; মোট 14) শুধু নিজের contract/ ও impl/ ডিরেক্টরি থেকে পড়া হয়েছে। Proposition-এর Y implementation-এ verify করা হয়েছে, তারপর divergence_kind (project code evidently Y target করে কি না) ও contract_specificity (dedicated statement নাকি generic/copy-paste/generator) code করা হয়েছে। কোনো item compile বা execute করা হয়নি।

## Difficult items
- Q31, Q34, Q39: contract-এর annotation (AddCommentReq body, ControllerServiceEntity, Position array) evident copy-paste/generator error; তাই GENERIC (confidence 2)। Q35-এ একই ধরনের ভুল হলেও explicit @Success annotation থাকায় SPECIFIC।
- Q29: handler সব error-কে 400 করে, 404 branch নেই, তাই ACCIDENTAL; তবে handler-এর 400 explicit লেখা, তাই confidence 2।
- Q27/Q37: `if field != ""` guard explicit branch, তাই DELIBERATE; Q37-এর spec নিজের prose-এর সাথে contradictory (object/relation required:true), তাই GENERIC।
- Q33: explicit else-branch setParent(null) থাকায় DELIBERATE, যদিও contract-এর উল্টো।
- Q36: POST-এ session attribute set করা হয়নি (GET path-এ হয়), omission বলে ACCIDENTAL।
- Q40: segmentID ignore ও ownership check নেই, ACCIDENTAL।

## Limitations
ভিন্ন item-এর ফাইল তুলনা করা হয়নি। কোনো runtime data নেই, তাই Q36/Q40-এর মতো আচরণ শুধু source reading থেকে অনুমিত। Q26-এ route-level middleware group-টি দেখা যায়নি, শুধু middleware-এর behaviour।

## Boundary incidents
কোনো নেই।
