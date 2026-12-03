# K8 b3 কোডিং রিপোর্ট

## Method
প্রতিটি item-এর proposition-কে ওই item-এর contract ও impl ফাইলের সাথে মিলিয়ে দেখেছি (grep/sed দিয়ে নির্দিষ্ট item path-এ)। Y কি সুস্পষ্ট project code দ্বারা তৈরি (explicit guard/branch/mapper/route) নাকি omission-এর side effect, তা দেখে divergence_kind ঠিক করেছি। Contract-এর X কি operation-specific statement নাকি shared/boilerplate, তা দেখে contract_specificity ঠিক করেছি।

## Difficult items
- V34: header না-থাকা omission ধরেছি (ACCIDENTAL); header shared component-এ declared, তাই GENERIC (confidence 2)।
- U02: description/filters domain model-এ নেই এবং MapStruct চুপচাপ বাদ দেয়; explicit exclusion নেই, তাই ACCIDENTAL (confidence 2)।
- V37: contract-এর GET আসলে swagger annotation থেকে generated; তবু operation-specific ধরে SPECIFIC।
- V39: contract-এ explicit 200, কিন্তু description GET থেকে copy-মনে হয়।
- U04: contract ও impl ফাইল identical (annotated source)।

## Limitations
কোনো runtime/ build করা হয়নি; শুধু static reading। V31-এর 422 পথ handleError-এর DecodeException branch ধরে বিচার করেছি।

## Boundary incidents
একটি ব্যর্থ `diff` কমান্ডে ভুল relative path দিয়ে অন্য item (V38) এর impl উল্লেখ করেছি (path আসলে ছিল না, কিছু পড়া হয়নি); কোনো ফাইল directory-র বাইরে বা অন্য item থেকে পড়া হয়নি।
