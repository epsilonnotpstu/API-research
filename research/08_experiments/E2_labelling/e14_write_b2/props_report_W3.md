# W3 b2 report (Bengali, technical terms in English)

## Method
প্রতিটি item (V15-V28) এর contract (OpenAPI/swagger) ও impl আলাদাভাবে পড়েছি; শুধু নির্দিষ্ট operation এর response status, schema field name, default ও error shape মিলিয়েছি। Item-এর মধ্যে তুলনা করিনি।

## Difficult items
- V15/V25: error body shape (Errors বনাম bare Error) এবং status code mapper থেকে নেওয়া; service layer দেখা যায়নি, তাই confidence 2।
- V16: contract-এর description ও aal parameter নিজেদের মধ্যে কিছুটা টানাপোড়েন; confidence 2।
- V27: contract-এর session_already_available দাবি impl-এ পাওয়া যায়নি; সবচেয়ে দুর্বল, confidence 1।
- V19/V20: contract-এর বাইরের status (503, 500); config/error নির্ভর।
- V21: contract-এ Authorization query parameter; impl header পড়ে। অন্য বিকল্প: impl সব HTTP method register করে।

## NONE items
নেই।

## Limitations
Service/persister layer (যেমন deleteContract, error definitions) item directory-তে নেই, তাই কিছু আচরণ অনুমান-নির্ভর। Line number আনুমানিক ঠিক।

## Boundary incidents
নেই।
