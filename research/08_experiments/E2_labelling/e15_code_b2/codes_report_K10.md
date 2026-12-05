# K10 কোডিং রিপোর্ট (e15_code_b2)

## Method
প্রতিটি item (G016-G030, 14টি) এর proposition পড়ে শুধু ওই item-এর `contract/` ও `impl/` ফাইল দেখা হয়েছে (explicit path দিয়ে grep/sed)। কোনো item-এর সাথে অন্য item তুলনা করা হয়নি। কোড চালানো হয়নি।

## Difficult items
- G018: sentinel ObjectId ইচ্ছাকৃতভাবে stored, কিন্তু response-এ `if doc.owner_id` truthiness check-এর কারণে প্রকাশ পায়; ACCIDENTAL (confidence 2)।
- G025: publicProcedure explicit choice, কিন্তু sibling route protected; DELIBERATE (confidence 2)।
- G022, G027, G030: contract annotation সম্ভবত copy-paste; তবু operation-level ও dedicated হওয়ায় SPECIFIC।
- G017: contract শুধু 404 declare করে (422 framework default), তাই GENERIC।

## Limitations
Intent শুধু কোড থেকে অনুমান; history নেই। Rationale 40 শব্দের মধ্যে।

## Boundary incidents
কোনো অনাকাঙ্ক্ষিত boundary access হয়নি। শুধু TASK_CODE.md, PROTOCOL.md (প্রথম ৫০ লাইন) ও item directory পড়া হয়েছে। (Items-এর নাম X নয়, G-prefixed ছিল।) Scratch script বাইরে scratchpad-এ লেখা হয়েছে।
