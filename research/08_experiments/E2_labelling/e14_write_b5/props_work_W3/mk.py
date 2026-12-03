import csv
FM="opba-rest-api-shared/src/main/java/de/adorsys/opba/restapi/shared/service/FacadeResponseMapper.java"
PIS="opba-banking-rest-api/src/main/resources/static/tpp_banking_api_pis.yml"
D="documentation/src/main/resources/openapi/ditto-api-2.yml"
R=[
("U17","POST /v1/banking/pis/payments/{payment-product}: contract says the only response is 202 ACCEPTED with a paymentInitiationResponse body; implementation does respond with status 200 OK and the mapped body when the facade result is a success.",
 f"U17/contract/{PIS}#/paths/~1v1~1banking~1pis~1payments~1{{payment-product}}/post/responses/202",
 f"U17/impl/{FM}:90-92",2),
("U18","GET /users/{userId}/tokens/dockstore: contract says it returns Dockstore tokens for the user; implementation does return the user's Quay tokens (query findQuayByUserId).",
 "U18/contract/dockstore-webservice/src/main/java/io/dockstore/webservice/resources/UserResource.java#226",
 "U18/impl/dockstore-webservice/src/main/java/io/dockstore/webservice/resources/UserResource.java:232",3),
("U19","PATCH /things/{thingId}: contract says an unrestricted WRITE permission on the thing's root resource is required, else 403; implementation does authorize a merge when only partial WRITE exists on the root and every merge-patch leaf has unrestricted WRITE.",
 f"U19/contract/{D}#/paths/~1things~1{{thingId}}/patch/description,responses/403",
 "U19/impl/services/concierge/enforcement/src/main/java/org/eclipse/ditto/services/concierge/enforcement/ThingCommandEnforcement.java:892-901",2),
("U20","GET /things/{thingId}: contract says the Thing field _revision is a string; implementation does serialise _revision as a JSON number (long) and _metadata as a JSON object, where the contract declares a string.",
 f"U20/contract/{D}#/components/schemas/Thing/properties/_revision",
 "U20/impl/model/things/src/main/java/org/eclipse/ditto/model/things/ImmutableThing.java:497-499;U20/impl/model/things/src/main/java/org/eclipse/ditto/model/things/Thing.java:606",2),
("U21","PUT /policies/{policyId}/entries/{label}: contract says the PolicyEntry body accepts allowedImportAdditions; implementation does build the stored entry from subjects, resources and importable only, so the entry has an empty allowedImportAdditions set.",
 "U21/contract/documentation/src/main/resources/openapi/sources/schemas/policies/policyEntry.yml#properties/allowedImportAdditions",
 "U21/impl/gateway/service/src/main/java/org/eclipse/ditto/gateway/service/endpoints/routes/policies/PolicyEntriesRoute.java:179-191",2),
("U22","GET /connections/{connectionId}: contract says the Connection response schema lists its properties, none named processorPoolSize; implementation does return processorPoolSize (always set) and credentials and trustedCertificates when present in the response JSON.",
 f"U22/contract/{D}#/components/schemas/Connection,NewConnection",
 "U22/impl/connectivity/model/src/main/java/org/eclipse/ditto/connectivity/model/ImmutableConnection.java:401,413-417",1),
("U23","GET /users/{userId}: contract says the only response is a default response with a User body; implementation does return status 400 with message \"User not found.\" when no user has that id.",
 "U23/contract/dockstore-webservice/src/main/resources/openapi3/openapi.yaml:6307-6313",
 "U23/impl/dockstore-webservice/src/main/java/io/dockstore/webservice/resources/UserResource.java:203-206",2),
("U24","GET /organizations/{org_id}/projects: contract says the slug query parameter filters projects by slug; implementation does apply the slug condition using the value of the name parameter.",
 "U24/contract/src/main/java/com/epam/ta/reportportal/ws/controller/OrganizationProjectController.java#slug parameter (\"Filter projects by slug\")",
 "U24/impl/src/main/java/com/epam/ta/reportportal/ws/controller/OrganizationProjectController.java:119-122",3),
("U25","PUT /analytics/dashboards/{dashboardId}: contract says each Widget in the dashboard body may carry a description; implementation does map widgets to a model with id, title, type, layout and request fields only, so a widget description is absent from the stored and returned dashboard.",
 "U25/contract/gravitee-apim-rest-api/gravitee-apim-rest-api-management-v2/gravitee-apim-rest-api-management-v2-rest/src/main/resources/openapi/openapi-analytics.yaml:1720-1723",
 "U25/impl/gravitee-apim-rest-api/gravitee-apim-rest-api-service/src/main/java/io/gravitee/apim/core/dashboard/model/DashboardWidget.java:34-38;U25/impl/gravitee-apim-rest-api/gravitee-apim-rest-api-management-v2/gravitee-apim-rest-api-management-v2-rest/src/main/java/io/gravitee/rest/api/management/v2/rest/mapper/DashboardMapper.java:47-48",2),
("U26","POST /p2p/preheat/instances: contract says status 201 returns an InstanceCreatedResp body with the created instance id; implementation does return status 201 with an empty response body.",
 "U26/contract/api/v2.0/swagger.yaml:959-962,2030-2035",
 "U26/impl/src/server/v2.0/handler/preheat.go:67-71",3),
("U27","DELETE /projects/{project_name}/preheat/policies/{preheat_policy_name}: contract says an unknown project yields 404; implementation does return status 403 for a non-admin caller when the project name does not exist, before any 404 lookup.",
 "U27/contract/api/v2.0/swagger.yaml:918-931",
 "U27/impl/src/server/v2.0/handler/preheat.go:264-266;U27/impl/src/server/v2.0/handler/base.go:69-74",1),
("U28","GET /v1/{projectName}/widget/multilevel/{widgetId}: contract says the attributes query parameter is optional (required=false); implementation does respond with status 500 when attributes is absent and the widget content is loaded.",
 "U28/contract/src/main/java/com/epam/ta/reportportal/ws/controller/WidgetController.java#93",
 "U28/impl/src/main/java/com/epam/ta/reportportal/core/widget/impl/GetWidgetHandlerImpl.java:152",2),
("U29","GET /v1/banking/pis/payments/{payment-product}: contract says the only response is 200 OK with a paymentInitiationWithStatusResponse body; implementation does respond with status 202, a Location header and Redirect-Code header for redirect results, and status 202 with empty body for redirect-error results.",
 f"U29/contract/{PIS}#/paths/~1v1~1banking~1pis~1payments~1{{payment-product}}/get/responses",
 f"U29/impl/{FM}:69-88",2),
("U30","GET /v1/project/{projectName}/preference/: contract says the path variable is projectName; implementation does map this trailing-slash route with {projectName} while the handler binds projectKey, so requests to it return status 500.",
 "U30/contract/src/main/java/com/epam/reportportal/base/ws/controller/ProjectController.java:302",
 "U30/impl/src/main/java/com/epam/reportportal/base/ws/controller/ProjectController.java:302-307",1),
]
with open("props_W3.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["item_id","proposition","contract_locators","impl_locators","confidence"])
    for r in R:
        assert len(r[1].split(":",1)[1].split())<=60
        print(r[0],len(r[1].split())-0)
        w.writerow(r)
