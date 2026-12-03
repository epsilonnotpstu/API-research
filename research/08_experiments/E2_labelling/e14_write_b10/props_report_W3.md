# W3 b10 report (Bengali, technical terms in English)

## Method
Prottek item-er contract (OpenAPI/swagger/annotation) ar impl file pora hoyeche; shudhu oi item-er directory byabohar kora hoyeche. Contract-er status code, media type, response shape, route ar parameter-ke impl handler-er sathe milano hoyeche. Cross-item tulona kora hoyni.

## Difficult items
- Q52: contract-impl-er spasto mismatch pawa jayni; CSV/GPX variant-er deviceId handling-ke proposition kora hoyeche (confidence 1).
- Q51: auth ar loginFlows response-e mapper-e ignore kora hoy; confidence 2.
- Q54, Q56, Q60: contract ar impl ekoi Go source theke generate; swagger JSON-er sathe router milano hoyeche. Q54-te contract-er engine/ladon/handler.go impl-er identical, tai swagger JSON-ke contract dhora hoyeche.
- Q61: contract ar impl FlowFileQueueResource.java identical (diff koreo same); annotation (response = DropRequestEntity) vs actual return (ListingRequestEntity) tulona kora hoyeche.

## NONE items
Kono NONE nei.

## Limitations
Runtime run kora hoyni; Q59-er 404 vs 500 store-er error translation (ErrResourceNotFound) theke anumanik, handler-e 404 branch dekha jayni. Q57-er mail path static reading.

## Boundary incidents
Kono nei.
