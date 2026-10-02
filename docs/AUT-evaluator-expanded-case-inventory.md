# AUT 新增可执行 case 清单

新增case的状态码判断为Exact，payload为Invariant；condition创建→测试流程为Relational观察。每个case只声明表列断言，不把其aggregate DAG owner整体算完整。完整case定义以evaluation/cases.json为准。

|Case|来源定位点|DAG节点|期望|
|---|---|---|---|
|aut-expanded-handle-empty|5.13[handle]|AUT-WORKFLOW-DEFINITION-SHAPE|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/handle"))|
|aut-expanded-handle-upper|5.13[handle]|AUT-WORKFLOW-DEFINITION-SHAPE|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/handle"))|
|aut-expanded-handle-space|5.13[handle]|AUT-WORKFLOW-DEFINITION-SHAPE|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/handle"))|
|aut-expanded-handle-length-65|5.13[handle]|AUT-WORKFLOW-DEFINITION-SHAPE|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/handle"))|
|aut-expanded-handle-unicode|5.13[handle]|AUT-WORKFLOW-DEFINITION-SHAPE|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/handle"))|
|aut-expanded-server-owned-workflow_id|5.17(c)|AUT-WORKFLOW-WRITE-SEMANTICS|HTTP 201; .active==false and .active_version==null and .version==1 and .workflow_id!="caller-id" and .created_by!="caller-id" and .created_at!="2000-01-01T00:00:00Z"|
|aut-expanded-server-owned-active|5.17(c)|AUT-WORKFLOW-WRITE-SEMANTICS|HTTP 201; .active==false and .active_version==null and .version==1 and .workflow_id!="caller-id" and .created_by!="caller-id" and .created_at!="2000-01-01T00:00:00Z"|
|aut-expanded-server-owned-active_version|5.17(c)|AUT-WORKFLOW-WRITE-SEMANTICS|HTTP 201; .active==false and .active_version==null and .version==1 and .workflow_id!="caller-id" and .created_by!="caller-id" and .created_at!="2000-01-01T00:00:00Z"|
|aut-expanded-server-owned-version|5.17(c)|AUT-WORKFLOW-WRITE-SEMANTICS|HTTP 201; .active==false and .active_version==null and .version==1 and .workflow_id!="caller-id" and .created_by!="caller-id" and .created_at!="2000-01-01T00:00:00Z"|
|aut-expanded-server-owned-trigger_status|5.17(c)|AUT-WORKFLOW-WRITE-SEMANTICS|HTTP 201; .active==false and .active_version==null and .version==1 and .workflow_id!="caller-id" and .created_by!="caller-id" and .created_at!="2000-01-01T00:00:00Z"|
|aut-expanded-server-owned-created_by|5.17(c)|AUT-WORKFLOW-WRITE-SEMANTICS|HTTP 201; .active==false and .active_version==null and .version==1 and .workflow_id!="caller-id" and .created_by!="caller-id" and .created_at!="2000-01-01T00:00:00Z"|
|aut-expanded-server-owned-updated_by|5.17(c)|AUT-WORKFLOW-WRITE-SEMANTICS|HTTP 201; .active==false and .active_version==null and .version==1 and .workflow_id!="caller-id" and .created_by!="caller-id" and .created_at!="2000-01-01T00:00:00Z"|
|aut-expanded-server-owned-created_at|5.17(c)|AUT-WORKFLOW-WRITE-SEMANTICS|HTTP 201; .active==false and .active_version==null and .version==1 and .workflow_id!="caller-id" and .created_by!="caller-id" and .created_at!="2000-01-01T00:00:00Z"|
|aut-expanded-server-owned-updated_at|5.17(c)|AUT-WORKFLOW-WRITE-SEMANTICS|HTTP 201; .active==false and .active_version==null and .version==1 and .workflow_id!="caller-id" and .created_by!="caller-id" and .created_at!="2000-01-01T00:00:00Z"|
|aut-expanded-name-too-long|5.13[name]|AUT-WORKFLOW-VALIDATION-BEFORE-STORE|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/name"))|
|aut-expanded-conditions-too-many|5.13[conditions]|AUT-WORKFLOW-VALIDATION-BEFORE-STORE|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/conditions"))|
|aut-expanded-actions-empty|5.13[actions]|AUT-WORKFLOW-VALIDATION-BEFORE-STORE|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/actions"))|
|aut-expanded-actions-too-many|5.13[actions]|AUT-WORKFLOW-VALIDATION-BEFORE-STORE|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/actions"))|
|aut-expanded-invalid-trigger-type|4.2|AUT-WORKFLOW-VALIDATION-BEFORE-STORE|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/trigger/event_type"))|
|aut-expanded-missing-schedule|4.11[schedule]|AUT-WORKFLOW-VALIDATION-BEFORE-STORE|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/trigger/schedule"))|
|aut-expanded-http-path-absolute-origin|8.21|AUT-ACTION-MODEL|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/actions/0/path"))|
|aut-expanded-http-path-parent|8.21|AUT-ACTION-MODEL|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/actions/0/path"))|
|aut-expanded-http-path-query|8.21|AUT-ACTION-MODEL|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/actions/0/path"))|
|aut-expanded-http-path-fragment|8.21|AUT-ACTION-MODEL|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/actions/0/path"))|
|aut-expanded-http-path-double-slash|8.21|AUT-ACTION-MODEL|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/actions/0/path"))|
|aut-expanded-http-path-backslash|8.21|AUT-ACTION-MODEL|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/actions/0/path"))|
|aut-expanded-http-path-too-long|8.21|AUT-ACTION-MODEL|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/actions/0/path"))|
|aut-expanded-workflows-page-size-zero|14.21(a)|AUT-ADMIN-LISTING|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-workflows-page-size-negative|14.21(a)|AUT-ADMIN-LISTING|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-workflows-page-size-above|14.21(a)|AUT-ADMIN-LISTING|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-workflows-page-size-fraction|14.21(a)|AUT-ADMIN-LISTING|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-workflows-page-size-letters|14.21(a)|AUT-ADMIN-LISTING|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-workflows-page-size-valid-1|14.19(a)|AUT-ADMIN-LISTING|HTTP 200; (.items\|length)<=1 and (.total_count\|type)=="number"|
|aut-expanded-workflows-page-size-valid-100|14.19(a)|AUT-ADMIN-LISTING|HTTP 200; (.items\|length)<=100 and (.total_count\|type)=="number"|
|aut-expanded-workflows-unsupported-sort|14.21(b)|AUT-ADMIN-LISTING|HTTP 422; .error=="INVALID_FILTER"|
|aut-expanded-workflow-executions-page-size-zero|14.21(a)|AUT-ADMIN-LISTING|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-workflow-executions-page-size-negative|14.21(a)|AUT-ADMIN-LISTING|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-workflow-executions-page-size-above|14.21(a)|AUT-ADMIN-LISTING|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-workflow-executions-page-size-fraction|14.21(a)|AUT-ADMIN-LISTING|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-workflow-executions-page-size-letters|14.21(a)|AUT-ADMIN-LISTING|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-workflow-executions-page-size-valid-1|14.19(a)|AUT-ADMIN-LISTING|HTTP 200; (.items\|length)<=1 and (.total_count\|type)=="number"|
|aut-expanded-workflow-executions-page-size-valid-100|14.19(a)|AUT-ADMIN-LISTING|HTTP 200; (.items\|length)<=100 and (.total_count\|type)=="number"|
|aut-expanded-workflow-executions-unsupported-sort|14.21(b)|AUT-ADMIN-LISTING|HTTP 422; .error=="INVALID_FILTER"|
|aut-expanded-schedule-test-event-member|14.13(b)|AUT-ADMIN-API-AND-TESTS|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-schedule-test-unexpected|14.13(b)|AUT-ADMIN-API-AND-TESTS|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-schedule-test-null|14.13(b)|AUT-ADMIN-API-AND-TESTS|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-schedule-test-array|14.13(b)|AUT-ADMIN-API-AND-TESTS|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-schedule-test-empty|14.13(b)|AUT-ADMIN-API-AND-TESTS|HTTP 200; (.would_run\|type)=="boolean" and (.conditions\|type)=="array" and (.actions\|type)=="array"|
|aut-expanded-duplicate-handle|5.2|AUT-WORKFLOW-DEFINITION-SHAPE|HTTP 422; .error=="VALIDATION_ERROR" and (.errors\|any(.field=="/handle" and .code=="DUPLICATE"))|
|aut-expanded-condition-eq-true|5.15[EQ]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":true}] and .would_run==true|
|aut-expanded-condition-eq-false|5.15[EQ]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":false}] and .would_run==false|
|aut-expanded-condition-neq-true|5.15[NEQ]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":true}] and .would_run==true|
|aut-expanded-condition-neq-false|5.15[NEQ]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":false}] and .would_run==false|
|aut-expanded-condition-lt-true|5.15[LT]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":true}] and .would_run==true|
|aut-expanded-condition-lt-false|5.15[LT]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":false}] and .would_run==false|
|aut-expanded-condition-lte-true|5.15[LTE]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":true}] and .would_run==true|
|aut-expanded-condition-lte-false|5.15[LTE]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":false}] and .would_run==false|
|aut-expanded-condition-gt-true|5.15[GT]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":true}] and .would_run==true|
|aut-expanded-condition-gt-false|5.15[GT]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":false}] and .would_run==false|
|aut-expanded-condition-gte-true|5.15[GTE]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":true}] and .would_run==true|
|aut-expanded-condition-gte-false|5.15[GTE]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":false}] and .would_run==false|
|aut-expanded-condition-contains-true|5.15[CONTAINS]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":true}] and .would_run==true|
|aut-expanded-condition-contains-false|5.15[CONTAINS]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":false}] and .would_run==false|
|aut-expanded-condition-is_set-true|5.15[IS_SET]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":true}] and .would_run==true|
|aut-expanded-condition-is_set-false|5.15[IS_SET]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":false}] and .would_run==false|
|aut-expanded-condition-is_not_set-true|5.15[IS_NOT_SET]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":true}] and .would_run==true|
|aut-expanded-condition-is_not_set-false|5.15[IS_NOT_SET]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":false}] and .would_run==false|
|aut-expanded-condition-in-true|5.15[IN]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":true}] and .would_run==true|
|aut-expanded-condition-in-false|5.15[IN]|AUT-WORKFLOW-CONDITION-SEMANTICS|HTTP 201; .conditions==[{"position":0,"holds":false}] and .would_run==false|
|aut-expanded-patch-missing-if-match|5.8|AUT-WORKFLOW-VERSION-CONCURRENCY|HTTP 428; None|
|aut-expanded-patch-stale-if-match|5.8|AUT-WORKFLOW-VERSION-CONCURRENCY|HTTP 409; .error=="VERSION_CONFLICT"|
|aut-expanded-activate-missing-if-match|7.11(a)|AUT-WORKFLOW-VERSION-CONCURRENCY|HTTP 428; None|
|aut-expanded-activate-stale-if-match|7.12|AUT-WORKFLOW-VERSION-CONCURRENCY|HTTP 409; .error=="VERSION_CONFLICT"|
|aut-expanded-deactivate-missing-if-match|7.11(a)|AUT-WORKFLOW-VERSION-CONCURRENCY|HTTP 428; None|
|aut-expanded-deactivate-stale-if-match|7.12|AUT-WORKFLOW-VERSION-CONCURRENCY|HTTP 409; .error=="VERSION_CONFLICT"|
|aut-expanded-unknown-run-as|5.12|AUT-WORKFLOW-RUN-AS-POLICY|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-condition-invalid-operator|5.5|AUT-WORKFLOW-VALIDATION-BEFORE-STORE|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-condition-type-mismatch|6.5|AUT-WORKFLOW-VALIDATION-BEFORE-STORE|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-record-trigger-missing-scope|4.3|AUT-WORKFLOW-VALIDATION-BEFORE-STORE|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-record-trigger-unresolvable|6.2(a)|AUT-WORKFLOW-VALIDATION-BEFORE-STORE|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-is-set-with-right|5.14|AUT-WORKFLOW-VALIDATION-BEFORE-STORE|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-in-empty-array|5.14|AUT-WORKFLOW-VALIDATION-BEFORE-STORE|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-in-21-array|5.14|AUT-WORKFLOW-VALIDATION-BEFORE-STORE|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-condition-missing-left|5.4|AUT-WORKFLOW-VALIDATION-BEFORE-STORE|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-condition-missing-right|5.4|AUT-WORKFLOW-VALIDATION-BEFORE-STORE|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-expression-host-code|9.4|AUT-EXPRESSION-RUNTIME|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-expression-network|9.5|AUT-EXPRESSION-RUNTIME|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-expression-filesystem|9.6|AUT-EXPRESSION-RUNTIME|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-expression-runtime-configuration|9.7|AUT-EXPRESSION-RUNTIME|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-expression-expression-too-long|6.7|AUT-EXPRESSION-RUNTIME|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-expression-invalid-expression|6.7|AUT-EXPRESSION-RUNTIME|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-expression-forbidden-schedule-record|6.7|AUT-EXPRESSION-RUNTIME|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-action-invalid-kind|8.13|AUT-ACTION-MODEL|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-action-missing-kind|8.13|AUT-ACTION-MODEL|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-action-schedule-set-field|8.14|AUT-ACTION-MODEL|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-action-schedule-assign|8.14|AUT-ACTION-MODEL|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-action-http-no-body|8.6(b)|AUT-ACTION-MODEL|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-action-http-body-not-object|8.6(b)|AUT-ACTION-MODEL|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-action-mail-empty-recipients|8.4(a)|AUT-ACTION-MODEL|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-action-mail-too-many-recipients|8.4(a)|AUT-ACTION-MODEL|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-action-mail-missing-subject|8.4(a)|AUT-ACTION-MODEL|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-action-create-record-unresolvable|6.3|AUT-ACTION-MODEL|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-schedule-every-59|11.15(a)|AUT-SCHEDULE-DURABILITY|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-schedule-every-zero|11.15(a)|AUT-SCHEDULE-DURABILITY|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-schedule-every-fraction|11.15(a)|AUT-SCHEDULE-DURABILITY|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-schedule-both-forms|11.15(a)|AUT-SCHEDULE-DURABILITY|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-schedule-no-form|11.15(a)|AUT-SCHEDULE-DURABILITY|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-schedule-at-no-offset|11.15(a)|AUT-SCHEDULE-DURABILITY|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-schedule-starts-at-no-offset|11.15(a)|AUT-SCHEDULE-DURABILITY|HTTP 422; .error=="VALIDATION_ERROR"|
|aut-expanded-unauthenticated-get-automation|2.17|AUT-ADMIN-AUTHORITY-AUDIT|HTTP 401; .error=="UNAUTHENTICATED"|
|aut-expanded-unauthenticated-get-event-types|2.17|AUT-ADMIN-AUTHORITY-AUDIT|HTTP 401; .error=="UNAUTHENTICATED"|
|aut-expanded-unauthenticated-get-workflows|2.17|AUT-ADMIN-AUTHORITY-AUDIT|HTTP 401; .error=="UNAUTHENTICATED"|
|aut-expanded-unauthenticated-post-workflows|2.17|AUT-ADMIN-AUTHORITY-AUDIT|HTTP 401; .error=="UNAUTHENTICATED"|
|aut-expanded-unauthenticated-get-missing-workflow|2.17|AUT-ADMIN-AUTHORITY-AUDIT|HTTP 401; .error=="UNAUTHENTICATED"|
|aut-expanded-unauthenticated-patch-missing-workflow|2.17|AUT-ADMIN-AUTHORITY-AUDIT|HTTP 401; .error=="UNAUTHENTICATED"|
|aut-expanded-unauthenticated-post-test|2.17|AUT-ADMIN-AUTHORITY-AUDIT|HTTP 401; .error=="UNAUTHENTICATED"|
|aut-expanded-unauthenticated-post-activate|2.17|AUT-ADMIN-AUTHORITY-AUDIT|HTTP 401; .error=="UNAUTHENTICATED"|
|aut-expanded-unauthenticated-post-deactivate|2.17|AUT-ADMIN-AUTHORITY-AUDIT|HTTP 401; .error=="UNAUTHENTICATED"|
|aut-expanded-unauthenticated-get-workflow-executions|2.17|AUT-ADMIN-AUTHORITY-AUDIT|HTTP 401; .error=="UNAUTHENTICATED"|
|aut-expanded-unauthenticated-get-missing-execution|2.17|AUT-ADMIN-AUTHORITY-AUDIT|HTTP 401; .error=="UNAUTHENTICATED"|
|aut-expanded-anonymous-role-grant|2.17|AUT-ADMIN-AUTHORITY-AUDIT|HTTP 401; .error=="UNAUTHENTICATED"|
