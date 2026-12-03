# K8 কোডিং রিপোর্ট (batch b1)

## Method
প্রতিটি item (V01, V03, V05–V16; মোট ১৪টি) শুধু নিজের directory থেকে পড়েছি। proposition-এর Y impl-এ যাচাই করেছি, তারপর contract-এর X দেখেছি। Python/grep শুধু explicit item path-এ চালিয়েছি।

## Difficult items
- V06/V10: hardcoded `PAYMENT_PRODUCT_SEPA` (documented "default") বনাম controller-এ paymentProduct অব্যবহৃত। Named constant ও explicit call দেখে DELIBERATE (confidence 2) দিয়েছি।
- V08: `addAll` আছে কিন্তু আগের list clear হয় না; omission ধরে ACCIDENTAL (confidence 2)।
- V07: 404 mapping-এর exception mapper দেওয়া নেই; explicit guard দেখে DELIBERATE। Contract-এ শুধু shared $ref response, তাই GENERIC।
- V12: contract-এ 404 declared, কিন্তু description generator-style; SPECIFIC (confidence 2)।
- V05: contract-এ ListResult ref সম্ভবত copy-paste, তবুও dedicated ref হিসেবে SPECIFIC।

## Limitations
কোনো execution/compile করা হয়নি; exception-to-status mapping শুধু দেওয়া ফাইল থেকে অনুমান। V02, V04 items.csv-তে নেই।

## Boundary incidents
কোনো নেই।
