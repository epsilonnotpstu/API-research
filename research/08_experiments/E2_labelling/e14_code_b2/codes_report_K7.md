# K7 কোডিং রিপোর্ট (batch b2, V17-V30)

## Method
প্রতিটি item আলাদাভাবে পড়া হয়েছে: proposition যাচাই করে impl-এ Y-এর উৎস (explicit guard, annotation, default, exception mapper, বা omission) এবং contract-এ X-এর ধরন (dedicated prose/default/status বনাম shared $ref ও generator boilerplate) দেখা হয়েছে। Item-এর মধ্যে cross-comparison করা হয়নি। কোনো source চালানো বা compile করা হয়নি।

## Difficult items
- V22: contract-এর 401/403/500 shared boilerplate $ref, তাই GENERIC; 404 mapping এই files-এ নেই, শুধু exception throw দেখা গেছে (confidence 2)।
- V27: getLoginFlow-এ session check নেই; এটি omission ধরে ACCIDENTAL, কিন্তু design-choice হওয়ার সম্ভাবনা আছে (confidence 2)।
- V24: contract-এর শুধু example আছে, normative নয়; SPECIFIC ধরা হয়েছে।
- V20: else-branch default 500; DELIBERATE ধরা হয়েছে, কিন্তু fallthrough হিসেবেও পড়া যায়।
- V21: contract-এর query Authorization generator annotation থেকে এসেছে, তাই GENERIC।

## Limitations
Runtime mapping (যেমন V22-এর 404) বা framework default দেখা যায়নি। Rationale 40 শব্দের মধ্যে।

## Boundary incidents
কোনো নেই।
