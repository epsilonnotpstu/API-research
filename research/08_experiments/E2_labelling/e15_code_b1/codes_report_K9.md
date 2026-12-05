# Code-structure reading রিপোর্ট (K9, batch b1)

## Method
- ১৪টি item (G001–G015, G006 নেই) প্রতিটি নিজের directory থেকে পড়া হয়েছে; item-এর মধ্যে তুলনা করা হয়নি।
- Implementation কোড (route registration, guard, response construction) এবং contract (spec/annotated source) পাশাপাশি পড়ে `divergence_kind` ও `contract_specificity` কোড করা হয়েছে। শুধু `grep`/`sed` ব্যবহার, কোনো execution নেই।

## Difficult items
- G007: restore() শুধু status guard ব্যবহার করে, purge_after check নেই। ACCIDENTAL (confidence 1); status guard explicit হওয়ায় DELIBERATE-ও যুক্তিসঙ্গত।
- G012: allow-list থেকে 'vision' বাদ, অথচ docs-এ আছে। stale list ধরে ACCIDENTAL (confidence 1)।
- G005: status array DTO-তে নেই, কিন্তু query explicit ভাবে select/aggregate করে; DELIBERATE (confidence 2)।
- G015: req.body[0] convention deliberate, কিন্তু object body-তে 500 হলো unhandled TypeError; ACCIDENTAL।
- G001: contract block `post` ও ভিন্ন path form-এ লেখা, implementation `put`; proposition-এর Y তবু সঠিক।
- G003/G004: contract-এ error response নেই/generated openapi; SPECIFIC ধরা হয়েছে (confidence 2)।

## Limitations
- Runtime যাচাই নেই; Express/FastAPI route-matching আচরণ কোড ও framework জ্ঞান থেকে অনুমিত।
- Intent অনুমান করা হয়েছে comment ও docs থেকে।

## Boundary incidents
- কোনো incident নেই। শুধু এই directory ও PROTOCOL.md (প্রথম ৫০ লাইন) পড়া হয়েছে; অন্য coder-এর output বা key/ পথ খোলা হয়নি।
