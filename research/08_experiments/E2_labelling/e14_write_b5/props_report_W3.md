# W3 b5 রিপোর্ট

## পদ্ধতি
TASK_WRITE.md পড়ার পর প্রতিটি item (U17-U30) এর contract ও impl আলাদাভাবে পড়েছি; item-এর মধ্যে তুলনা করিনি। প্রতিটির জন্য client-এর কাছে সবচেয়ে সরাসরি observable একটি discrepancy বেছে নির্ধারিত ফরম্যাটে proposition লিখেছি। শুধু read-only grep/sed/awk ব্যবহার করেছি, প্রতিটি search-এ explicit item path ছিল।

## কঠিন item
- U22 (GET /connections/{id}): contract-এর Connection schema ও impl serialisation-এর পার্থক্য সূক্ষ্ম (extra field processorPoolSize/credentials); confidence 1।
- U25 (PUT dashboards): use case কোড দেখা যায়নি; Widget `description` field mapper-এর domain model-এ নেই, সেটাই বেছেছি। PUT-এর "partial update" বর্ণনাও contract-এ বিভ্রান্তিকর, কিন্তু যাচাই করা যায়নি।
- U27 (DELETE policy): 403 বনাম 404 শুধু HasProjectPermission পড়ে অনুমান; confidence 1।
- U30: route-এ {projectName} কিন্তু parameter @PathVariable projectKey; Spring-এর আচরণ (500) কোড পড়ে অনুমান; confidence 1। U30/U24/U28-এ contract ও impl একই annotated source ফাইল (diff-এ অভিন্ন)।
- U20: contract-এ _revision/_metadata string, impl-এ number/object।

## NONE item
নেই।

## সীমাবদ্ধতা
runtime নেই, build/execute করিনি; কিছু আচরণ (U23 checkUser, U28 NPE, U30, U27) static reading থেকে অনুমান। U19-এ contract "unrestricted WRITE" বলে, impl partial-WRITE + leaf-check মানে।

## Boundary incident
নেই। PROTOCOL.md পড়িনি, কোনো বাইরের ফাইল খুলিনি।
