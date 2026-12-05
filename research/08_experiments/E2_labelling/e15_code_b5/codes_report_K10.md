# K10 report

**Method:** TASK_CODE.md, items.csv এবং শুধু G062, G063, G064 directory পড়েছি (items এর নাম X নয়, G)। প্রতিটি proposition ফাইলের সাথে মিলিয়েছি; grep শুধু explicit item path এ চালিয়েছি।

**Difficult items:** G062 এ 204 এর route handler (async_maps.get_collection_map) দেওয়া ফাইলে নেই, তাই MapOutsideCrs class ও docstring এর উপর নির্ভর করেছি (confidence 2)। G063 এ `phone[0]` array এর জন্য লেখা মনে হয় এবং দুই branch একই, তাই ACCIDENTAL। G064 এ `metadata!` type কিন্তু `@Optional()` আছে, তাই DELIBERATE।

**Limitations:** কোনো runtime data বা history নেই; execution করিনি।

**Boundary incidents:** নেই।
