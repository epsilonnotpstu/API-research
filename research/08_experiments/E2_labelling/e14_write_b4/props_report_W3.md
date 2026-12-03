# W3 রিপোর্ট (batch b4)

## পদ্ধতি
প্রতিটি item (U03-U16) আলাদাভাবে পড়েছি: contract (OpenAPI/annotated source) বনাম impl। cross-item তুলনা করিনি। প্রতিটি proposition এ একটি concrete, client-observable discrepancy বেছেছি এবং wording rules (banned words, 45 words সীমা) script দিয়ে যাচাই করেছি।

## কঠিন item
- U05, U16: impl এ CategoryResource নেই, শুধু CategoryServiceImpl; তাই HTTP status mapping দেখা যায়নি। confidence 1।
- U06, U07, U08, U12: contract ও impl এ একই controller ফাইল (byte-identical)। discrepancy ফাইলের ভিতরের annotation বনাম আচরণ থেকে নেওয়া (route template বনাম @PathVariable projectId; "launches" বর্ণনা বনাম user delete; projectKey যাচাই না হওয়া)। U12 এ confidence 1।
- U10: contract ও impl একই ফাইল; response = Token.class বনাম List<Token> return, দুর্বল প্রমাণ, confidence 1।
- U03: query parameter এ JAX-RS annotation না থাকা; request entity হিসেবে bind হওয়ার অনুমান framework আচরণ থেকে।
- U09: ImmutableConnection এর JsonFields সংজ্ঞা impl এ নেই; mqtt-5 enum পার্থক্য ConnectionType.java থেকে।

## NONE
- U15 (GET /users/user): User schema এর properties ও User.java এর Jackson-visible getters মিলে গেছে; কোনো discrepancy পাইনি। confidence 2।

## সীমাবদ্ধতা
- কোনো runtime নেই; exception-to-status mapping অনেক ক্ষেত্রে অনুমানভিত্তিক (U05, U06, U07, U16)।
- U13 এ idsOnly এর response shape impl এ দেখা যায়নি, শুধু parameter গ্রহণ নিশ্চিত।

## Boundary incident
নেই। PROTOCOL.md পড়িনি; শুধু TASK_WRITE.md ও item directory ব্যবহার করেছি।
