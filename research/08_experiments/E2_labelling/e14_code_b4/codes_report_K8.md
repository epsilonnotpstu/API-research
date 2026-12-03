# K8 কোডিং রিপোর্ট (batch b4)

**পদ্ধতি:** প্রতিটি item (U05-U19, ১৪টি) আলাদাভাবে শুধু নিজের contract/ ও impl/ ডিরেক্টরি থেকে পড়া হয়েছে। প্রতিটি proposition ফাইলের সাথে মিলিয়ে যাচাই করা হয়েছে; সবকটিতে Y implementation-এর সাথে মিলেছে।

**কঠিন item:**
- U06/U07: contract ও impl ফাইল identical; projectId বনাম projectName মিসম্যাচকে ACCIDENTAL ধরেছি। 500 status কোডে নেই, Spring-এর default আচরণ।
- U12: projectKey যাচাই না করা omission ধরেছি (validate() অন্য path-এ আছে)। Contract-কে GENERIC ধরেছি কারণ projectKey shared class-level prefix।
- U16: missing-category-তে else branch নেই; idempotent delete ইচ্ছাকৃত হতে পারে, তাই confidence 2।
- U08: contract-এ "launches" লেখা স্পষ্ট copy-paste, তবু explicit ApiOperation text হওয়ায় SPECIFIC।
- U05, U10, U13: contract specificity সীমারেখা, confidence 2।

**Limitations:** runtime আচরণ (যেমন 500, 204) code পড়ে অনুমান; কোনো execution করা হয়নি। Specificity-র সীমানা কিছুটা subjective।

**Boundary incident:** একই ডিরেক্টরিতে K7-এর ফাইলনাম (codes_K7.csv) ls-এ দেখা গেছে, খোলা হয়নি। shared scratchpad-এ একটি অন্য ফাইলের সাথে নাম সংঘর্ষ হওয়ায় আমি script codes_work_K8/-এ সরিয়েছি; অন্যের ফাইল পড়া হয়নি।
