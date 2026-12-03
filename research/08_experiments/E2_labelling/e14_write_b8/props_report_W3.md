# W3 b8 report

## Method
প্রতিটি item-এর contract ও impl আলাদাভাবে পড়েছি, শুধু নিজের directory ব্যবহার করেছি। প্রতিটির জন্য client-observable সবচেয়ে concrete discrepancy বেছেছি (status code, route, response shape, default, required parameter)।

## Difficult items
- Q30: `/auth/me` handler source দেওয়া নেই, শুধু dispatcher আছে; তাই proposition confidence 1 (invalid access token হলে 401 পথটি handler token পড়লে তবেই প্রযোজ্য)।
- Q25: contract path `/fs/mem/` বনাম impl `/fs/mem`; আমি sort=none আচরণ বেছেছি।
- Q35: response shape (object বনাম array) বেছেছি; count required কিনা form source ছাড়া যাচাই করা যায়নি।
- Q36: POST-এ session attribute সংরক্ষণ হয় না (GET-এর সাথে তুলনা), তাই পরবর্তী GET 404; এটি কোড পড়ে অনুমিত আচরণ।
- Q33/Q34: contract ও impl-এ ProjectResource/ControllerServiceResource হুবহু এক; পার্থক্য অন্য impl ফাইলে (ProjectQueryManager) বা annotation বনাম বাস্তব return type-এ।

## NONE items
- Q32: findFlags-এর parameter ও response মিলেছে; flag-scoped enrichers preload নিয়ে সন্দেহ ছিল কিন্তু `PreloadFlagTags` source নেই, তাই NONE (confidence 2)।

## Limitations
কিছু implementation অংশ (handler, form, entity) দেওয়া ছিল না। কোনো কোড চালানো হয়নি।

## Boundary incidents
কোনো নেই।
