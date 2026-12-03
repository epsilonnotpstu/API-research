import csv
G="U05/impl/gravitee-apim-rest-api/gravitee-apim-rest-api-service/src/main/java/io/gravitee/rest/api/service/impl/CategoryServiceImpl.java"
GC="/gravitee-apim-rest-api/gravitee-apim-rest-api-management/gravitee-apim-rest-api-management-rest/src/main/java/io/gravitee/rest/api/management/rest/resource/CategoryResource.java"
BT="/src/main/java/com/epam/ta/reportportal/ws/controller/BugTrackingSystemController.java"
UC="/src/main/java/com/epam/ta/reportportal/ws/controller/UserController.java"
DU="/src/main/java/io/dockstore/webservice/resources/UserResource.java"
DM="U09/impl/connectivity/model/src/main/java/org/eclipse/ditto/connectivity/model/"
DY="/documentation/src/main/resources/openapi/ditto-api-2.yml"
LC="/src/main/java/com/epam/ta/reportportal/ws/controller/LaunchController.java"
rows=[
("U05","DELIBERATE","GENERIC",2,G+":110-113","U05/contract/gravitee-apim-rest-api"+GC[len("/gravitee-apim-rest-api"):]+":73-85","findById tries findById then an explicit findByKey fallback (deliberate branch). Contract only names categoryId as path param with generic 200/500; no id-vs-key statement."),
("U06","ACCIDENTAL","SPECIFIC",2,"U06/impl"+BT+":78-82","U06/contract"+BT+":48,78","@PathVariable Long projectId has no matching template variable (template has projectName); wrong variable name, so Spring binding fails (500 inferred). Contract file identical; route template explicit."),
("U07","ACCIDENTAL","SPECIFIC",2,"U07/impl"+BT+":87-92","U07/contract"+BT+":48,87","Same as U06 for DELETE: projectId path variable not defined by template; wrong-name omission. Status 500 is inferred framework behaviour, not coded. Route template explicit."),
("U08","DELIBERATE","SPECIFIC",2,"U08/impl"+UC+":148-155;U08/impl/src/main/java/com/epam/ta/reportportal/core/user/impl/DeleteUserHandlerImpl.java:61-76","U08/contract"+UC+":152","Explicit @DeleteMapping deleteUsers handler builds DeleteBulkRS of deleted ids and errors. Contract has explicit ApiOperation text saying 'launches' (evident copy-paste wording)."),
("U09","DELIBERATE","SPECIFIC",3,DM+"ConnectionType.java:53;"+DM+"ImmutableConnection.java:388","U09/contract"+DY+":472-480","Explicit enum constant MQTT_5(\"mqtt-5\") serialised via getName(). Contract has an explicit connection type enum lacking mqtt-5."),
("U10","DELIBERATE","SPECIFIC",2,"U10/impl/dockstore-webservice"+DU[0:0]+"/src/main/java/io/dockstore/webservice/resources/UserResource.java:199-206","U10/contract/dockstore-webservice/src/main/java/io/dockstore/webservice/resources/UserResource.java:200","Explicit List<Token> return type and findGithubByUserId query. Contract annotation response=Token.class is explicit but has no responseContainer."),
("U11","DELIBERATE","SPECIFIC",2,"U11/impl/src/controller/scan/base_controller.go:725;U11/impl/src/controller/scan/base_controller.go:752-805","U11/contract/api/v2.0/swagger.yaml:1205-1236","Explicit ParseReportIDs, per-id loop and 'Logs of report' heading when several logs. Contract has operation-specific parameter description 'The report id' (type string), singular."),
("U12","ACCIDENTAL","GENERIC",2,"U12/impl/src/main/java/com/epam/ta/reportportal/core/launch/impl/GetLaunchHandlerImpl.java:340-361;U12/impl"+LC+":479-499","U12/contract"+LC+":107,479-483","exportLaunch loads launch by id and never checks project affiliation (validate() exists, unused here); projectKey unused. Omitted check. Contract only has shared class-level prefix, silent on scoping."),
("U13","DELIBERATE","GENERIC",2,"U13/impl/gateway/service/src/main/java/org/eclipse/ditto/gateway/service/endpoints/routes/connections/ConnectionsRoute.java:134-136","U13/contract"+DY+":26-40","Explicit parameterOptional(\"idsOnly\") with orElse(false) default. Contract declares no parameters on this operation: silence."),
("U14","DELIBERATE","SPECIFIC",3,"U14/impl/ui/router.go:63;U14/impl/api/repository.go:203-209","U14/contract/docs/swagger.yaml:577-597","Explicit beego route for /api/repositories/manifests and explicit CustomAbort(400) on empty repo_name/tag. Contract explicitly declares singular path with required params and only 200/500."),
("U16","ACCIDENTAL","SPECIFIC",2,G.replace("U05","U16")+":257-274","U16/contract"+GC+":195-202","if(isPresent) with no else: missing-category case has no branch, so void return yields 204. No explicit not-found handling or comment. Contract declares 204 and 500 explicitly."),
("U17","DELIBERATE","SPECIFIC",3,"U17/impl/opba-rest-api-shared/src/main/java/de/adorsys/opba/restapi/shared/service/FacadeResponseMapper.java:97-100","U17/contract/opba-banking-rest-api/src/main/resources/static/tpp_banking_api_pis.yml:34-36,118-120","handleSuccess explicitly builds ResponseEntity.status(OK) with mapped body. Contract lists only 202 ACCEPTED for initiatePayment."),
("U18","ACCIDENTAL","SPECIFIC",3,"U18/impl/dockstore-webservice/src/main/java/io/dockstore/webservice/resources/UserResource.java:225-232;U18/impl/dockstore-webservice/src/main/java/io/dockstore/webservice/jdbi/TokenDAO.java:62,70","U18/contract/dockstore-webservice/src/main/java/io/dockstore/webservice/resources/UserResource.java:226","getDockstoreUserTokens calls findQuayByUserId though findDockstoreByUserId exists: wrong-call copy-paste. Contract summary explicitly says Dockstore tokens."),
("U19","DELIBERATE","SPECIFIC",2,"U19/impl/services/concierge/enforcement/src/main/java/org/eclipse/ditto/services/concierge/enforcement/ThingCommandEnforcement.java:892-906","U19/contract"+DY+":637-642","enforceMergeThingCommand has explicit hasPartialPermissions branch checking merge leaves, with comments. Contract 403 text for PATCH requires unrestricted WRITE on root (text shared across operations)."),
]
w=csv.writer(open("codes_K8.csv","w",newline=""))
w.writerow("item_id,divergence_kind,contract_specificity,confidence,impl_locators,contract_locators,rationale".split(","))
for r in rows:
    assert len(r[6].split())<=40,(r[0],len(r[6].split()))
    w.writerow(r)
