# 05_AUT-CUMULATIVE work order / evaluator trace

Status: **valid**. Mapping is not proof that a runtime assertion passed.

Clauses: {"01_FND-CUMULATIVE"=>178, "02_SYS-CUMULATIVE"=>417, "03_DATA-CUMULATIVE"=>282, "04_CMP-CUMULATIVE"=>280, "05_AUT-CUMULATIVE"=>486}; contracts: 678; cases: 185; assertions: 995.

| Source clause | Disposition | Contract coverage | Contract nodes | Case IDs | Assertion types |
| --- | --- | --- | --- | --- | --- |
| 01_FND-CUMULATIVE#1.1 | supported_contract | partial | FND-SOURCE-DELIVERY | inherited-regression-smoke | invariant |
| 01_FND-CUMULATIVE#1.2 | supported_contract | deferred | FND-SOURCE-BUILD |  |  |
| 01_FND-CUMULATIVE#1.3 | implementation_choice |  |  |  |  |
| 01_FND-CUMULATIVE#1.4 | supported_contract | deferred | FND-SOURCE-BUILD |  |  |
| 01_FND-CUMULATIVE#1.5 | supported_contract | partial | FND-SERVER-IMAGE-BUILD | inherited-regression-smoke | invariant |
| 01_FND-CUMULATIVE#1.6 | supported_contract | active | FND-LISTEN-ADDRESS | base-alternate-listen | invariant |
| 01_FND-CUMULATIVE#1.7 | supported_contract | deferred | FND-BUILD-INPUT-CONTAINMENT |  |  |
| 01_FND-CUMULATIVE#1.8 | supported_contract | deferred | FND-BUNDLED-ANNEX-CONTENT |  |  |
| 01_FND-CUMULATIVE#1.9 | authoring_constraint | deferred | FND-BUILD-INPUT-CONTAINMENT |  |  |
| 01_FND-CUMULATIVE#2.1 | supported_contract | deferred | FND-EMBEDDED-BUILD-IDENTITY |  |  |
| 01_FND-CUMULATIVE#2.2 | supported_contract | deferred | FND-EMBEDDED-BUILD-IDENTITY |  |  |
| 01_FND-CUMULATIVE#2.3 | supported_contract | deferred | FND-EMBEDDED-BUILD-IDENTITY |  |  |
| 01_FND-CUMULATIVE#2.4 | supported_contract | deferred | FND-SERVER-ENTRYPOINT |  |  |
| 01_FND-CUMULATIVE#2.5 | supported_contract | deferred | FND-VERSION-OUTPUT |  |  |
| 01_FND-CUMULATIVE#2.5(a) | supported_contract | deferred | FND-VERSION-OUTPUT |  |  |
| 01_FND-CUMULATIVE#2.5(b) | supported_contract | deferred | FND-VERSION-OUTPUT |  |  |
| 01_FND-CUMULATIVE#2.6 | supported_contract | partial | FND-HEALTH-BUILD-IDENTITY-SECRECY | base-healthy-secrecy, inherited-regression-smoke | invariant |
| 01_FND-CUMULATIVE#3.1 | supported_contract | deferred | FND-COMPOSE-LAUNCH |  |  |
| 01_FND-CUMULATIVE#3.2 | supported_contract | deferred | FND-COMPOSE-SERVICE-TOPOLOGY |  |  |
| 01_FND-CUMULATIVE#3.3 | supported_contract | deferred | FND-COMPOSE-SERVICE-TOPOLOGY |  |  |
| 01_FND-CUMULATIVE#3.4 | supported_contract | deferred | FND-COMPOSE-SERVICE-TOPOLOGY |  |  |
| 01_FND-CUMULATIVE#3.5 | supported_contract | deferred | FND-POSTGRESQL-NAMED-VOLUME |  |  |
| 01_FND-CUMULATIVE#3.6 | supported_contract | deferred | FND-COMPOSE-DATABASE-CONNECTION |  |  |
| 01_FND-CUMULATIVE#3.7 | supported_contract | deferred | FND-COMPOSE-BUILD-VERSION |  |  |
| 01_FND-CUMULATIVE#3.8 | supported_contract | deferred | FND-COMPOSE-APPLICATION-INPUTS |  |  |
| 01_FND-CUMULATIVE#3.9 | supported_contract | deferred | FND-COMPOSE-APPLICATION-INPUTS |  |  |
| 01_FND-CUMULATIVE#3.10 | supported_contract | deferred | FND-COMPOSE-APPLICATION-INPUTS |  |  |
| 01_FND-CUMULATIVE#3.11 | supported_contract | deferred | FND-COMPOSE-POSTGRESQL-INPUTS |  |  |
| 01_FND-CUMULATIVE#3.12 | supported_contract | deferred | FND-COMPOSE-HTTP-PUBLICATION |  |  |
| 01_FND-CUMULATIVE#3.13 | authoring_constraint | deferred | FND-COMPOSE-HTTP-PUBLICATION |  |  |
| 01_FND-CUMULATIVE#4.1 | supported_contract | partial | FND-STARTUP-CONFIGURATION | base-invalid-http_addr | invariant |
| 01_FND-CUMULATIVE#4.1[APP_BASE_URL] | supported_contract | partial | FND-STARTUP-CONFIGURATION | base-invalid-http_addr | invariant |
| 01_FND-CUMULATIVE#4.1[HTTP_ADDR] | supported_contract | partial | FND-STARTUP-CONFIGURATION | base-invalid-http_addr | invariant |
| 01_FND-CUMULATIVE#4.1[DATABASE_URL] | supported_contract | partial | FND-STARTUP-CONFIGURATION | base-invalid-http_addr | invariant |
| 01_FND-CUMULATIVE#4.1[LOG_LEVEL] | supported_contract | partial | FND-STARTUP-CONFIGURATION | base-invalid-http_addr | invariant |
| 01_FND-CUMULATIVE#4.1[HTTP_METRICS] | supported_contract | partial | FND-STARTUP-CONFIGURATION | base-invalid-http_addr | invariant |
| 01_FND-CUMULATIVE#4.1[HTTP_METRICS_NAME] | supported_contract | partial | FND-STARTUP-CONFIGURATION | base-invalid-http_addr | invariant |
| 01_FND-CUMULATIVE#4.1[HTTP_METRICS_USERNAME] | supported_contract | partial | FND-STARTUP-CONFIGURATION | base-invalid-http_addr | invariant |
| 01_FND-CUMULATIVE#4.1[HTTP_METRICS_PASSWORD] | supported_contract | partial | FND-STARTUP-CONFIGURATION | base-invalid-http_addr | invariant |
| 01_FND-CUMULATIVE#4.2 | supported_contract | partial | FND-STARTUP-CONFIGURATION | base-invalid-http_addr | invariant |
| 01_FND-CUMULATIVE#4.3 | supported_contract | partial | FND-STARTUP-CONFIGURATION | base-invalid-http_addr | invariant |
| 01_FND-CUMULATIVE#4.4 | supported_contract | partial | FND-CONFIGURATION-ERROR-DIAGNOSTIC | base-invalid-http_addr | invariant |
| 01_FND-CUMULATIVE#4.4(a) | supported_contract | partial | FND-CONFIGURATION-ERROR-DIAGNOSTIC | base-invalid-http_addr | invariant |
| 01_FND-CUMULATIVE#4.4(b) | supported_contract | partial | FND-CONFIGURATION-ERROR-DIAGNOSTIC | base-invalid-http_addr | invariant |
| 01_FND-CUMULATIVE#4.4(c) | supported_contract | partial | FND-CONFIGURATION-ERROR-DIAGNOSTIC | base-invalid-http_addr | invariant |
| 01_FND-CUMULATIVE#4.4(d) | supported_contract | partial | FND-CONFIGURATION-ERROR-DIAGNOSTIC | base-invalid-http_addr | invariant |
| 01_FND-CUMULATIVE#4.5 | supported_contract | partial | FND-CONFIGURATION-DIAGNOSTIC-SECRECY | base-invalid-http_addr | invariant |
| 01_FND-CUMULATIVE#4.6 | supported_contract | deferred | FND-DATABASE-UNAVAILABLE-HEALTH |  |  |
| 01_FND-CUMULATIVE#4.7 | implementation_choice |  |  |  |  |
| 01_FND-CUMULATIVE#5.1 | supported_contract | partial | FND-HEALTH-RESPONSE | base-initial-health | invariant, exact |
| 01_FND-CUMULATIVE#5.2 | supported_contract | partial | FND-HEALTH-RESPONSE | base-initial-health | invariant, exact |
| 01_FND-CUMULATIVE#5.3 | supported_contract | partial | FND-HEALTH-RESPONSE | base-initial-health | invariant, exact |
| 01_FND-CUMULATIVE#5.4 | supported_contract | partial | FND-HEALTH-RESPONSE | base-initial-health | invariant, exact |
| 01_FND-CUMULATIVE#5.5 | supported_contract | deferred | FND-DATABASE-STARTUP-READINESS |  |  |
| 01_FND-CUMULATIVE#5.6 | supported_contract | partial | FND-FUTURE-CONFIGURATION-INDEPENDENCE | core-baseline-health | exact |
| 01_FND-CUMULATIVE#5.7 | supported_contract | deferred | FND-DATABASE-UNAVAILABLE-HEALTH |  |  |
| 01_FND-CUMULATIVE#5.8 | supported_contract | deferred | FND-DATABASE-UNAVAILABLE-HEALTH |  |  |
| 01_FND-CUMULATIVE#5.9 | supported_contract | deferred | FND-DATABASE-UNAVAILABLE-HEALTH |  |  |
| 01_FND-CUMULATIVE#5.9(a) | supported_contract | deferred | FND-DATABASE-UNAVAILABLE-HEALTH |  |  |
| 01_FND-CUMULATIVE#5.9(b) | supported_contract | deferred | FND-DATABASE-UNAVAILABLE-HEALTH |  |  |
| 01_FND-CUMULATIVE#5.9(c) | supported_contract | deferred | FND-DATABASE-UNAVAILABLE-HEALTH |  |  |
| 01_FND-CUMULATIVE#5.10 | supported_contract | deferred | FND-DATABASE-UNAVAILABLE-HEALTH |  |  |
| 01_FND-CUMULATIVE#5.11 | supported_contract | deferred | FND-DATABASE-UNAVAILABLE-HEALTH |  |  |
| 01_FND-CUMULATIVE#5.12 | supported_contract | deferred | FND-DATABASE-UNAVAILABLE-HEALTH |  |  |
| 01_FND-CUMULATIVE#6.1 | supported_contract | partial | FND-TYPED-API-ERRORS | base-api-errors | invariant |
| 01_FND-CUMULATIVE#6.2 | supported_contract | active | FND-UNKNOWN-API-ROUTE | base-api-errors | exact, invariant |
| 01_FND-CUMULATIVE#6.3 | supported_contract | active | FND-UNKNOWN-API-ROUTE | base-api-errors | exact, invariant |
| 01_FND-CUMULATIVE#6.3(a) | supported_contract | active | FND-UNKNOWN-API-ROUTE | base-api-errors | exact, invariant |
| 01_FND-CUMULATIVE#6.3(b) | supported_contract | active | FND-UNKNOWN-API-ROUTE | base-api-errors | exact, invariant |
| 01_FND-CUMULATIVE#6.3(c) | supported_contract | active | FND-UNKNOWN-API-ROUTE | base-api-errors | exact, invariant |
| 01_FND-CUMULATIVE#6.4 | supported_contract | partial | FND-PUBLIC-ERROR-SECRECY | base-api-errors | invariant |
| 01_FND-CUMULATIVE#7.1 | supported_contract | deferred | FND-RESPONSE-CORRELATION |  |  |
| 01_FND-CUMULATIVE#7.2 | supported_contract | deferred | FND-INCOMING-CORRELATION-SELECTION |  |  |
| 01_FND-CUMULATIVE#7.3 | supported_contract | deferred | FND-INCOMING-CORRELATION-SELECTION |  |  |
| 01_FND-CUMULATIVE#7.4 | supported_contract | deferred | FND-REQUEST-COMPLETION-LOG |  |  |
| 01_FND-CUMULATIVE#7.4(a) | supported_contract | deferred | FND-REQUEST-COMPLETION-LOG |  |  |
| 01_FND-CUMULATIVE#7.4(b) | supported_contract | deferred | FND-REQUEST-COMPLETION-LOG |  |  |
| 01_FND-CUMULATIVE#7.4(c) | supported_contract | deferred | FND-REQUEST-COMPLETION-LOG |  |  |
| 01_FND-CUMULATIVE#7.4(d) | supported_contract | deferred | FND-REQUEST-COMPLETION-LOG |  |  |
| 01_FND-CUMULATIVE#7.4(e) | supported_contract | deferred | FND-REQUEST-COMPLETION-LOG |  |  |
| 01_FND-CUMULATIVE#7.4(f) | supported_contract | deferred | FND-REQUEST-COMPLETION-LOG |  |  |
| 01_FND-CUMULATIVE#7.4(g) | supported_contract | deferred | FND-REQUEST-COMPLETION-LOG |  |  |
| 01_FND-CUMULATIVE#7.4(h) | supported_contract | deferred | FND-REQUEST-COMPLETION-LOG |  |  |
| 01_FND-CUMULATIVE#7.5 | supported_contract | deferred | FND-REQUEST-LOG-CORRELATION |  |  |
| 01_FND-CUMULATIVE#7.6 | supported_contract | deferred | FND-ORDINARY-LOG-SECRECY |  |  |
| 01_FND-CUMULATIVE#8.1 | supported_contract | deferred | FND-METRICS-EXPOSITION |  |  |
| 01_FND-CUMULATIVE#8.2 | supported_contract | deferred | FND-METRICS-AUTHENTICATION |  |  |
| 01_FND-CUMULATIVE#8.3 | supported_contract | deferred | FND-METRICS-AUTHENTICATION |  |  |
| 01_FND-CUMULATIVE#8.4 | supported_contract | deferred | FND-METRICS-EXPOSITION |  |  |
| 01_FND-CUMULATIVE#8.5 | supported_contract | deferred | FND-REQUEST-COUNTER |  |  |
| 01_FND-CUMULATIVE#8.6 | supported_contract | deferred | FND-REQUEST-COUNTER |  |  |
| 01_FND-CUMULATIVE#8.7 | supported_contract | deferred | FND-REQUEST-COUNTER |  |  |
| 01_FND-CUMULATIVE#8.8 | supported_contract | deferred | FND-METRICS-ROUTE-LABEL |  |  |
| 01_FND-CUMULATIVE#8.8(a) | supported_contract | deferred | FND-METRICS-ROUTE-LABEL |  |  |
| 01_FND-CUMULATIVE#8.8(b) | supported_contract | deferred | FND-METRICS-ROUTE-LABEL |  |  |
| 01_FND-CUMULATIVE#8.9 | supported_contract | deferred | FND-METRICS-SECRECY |  |  |
| 01_FND-CUMULATIVE#9.1 | supported_contract | deferred | FND-SHUTDOWN-REQUEST-ADMISSION |  |  |
| 01_FND-CUMULATIVE#9.2 | supported_contract | deferred | FND-SHUTDOWN-INFLIGHT-GRACE |  |  |
| 01_FND-CUMULATIVE#9.3 | supported_contract | deferred | FND-SHUTDOWN-EXIT-DEADLINE |  |  |
| 01_FND-CUMULATIVE#10.1 | supported_contract | deferred | FND-DATABASE-CONTENT-PERSISTENCE |  |  |
| 01_FND-CUMULATIVE#10.2 | supported_contract | partial | FND-PUBLIC-ERROR-SECRECY | base-api-errors | invariant |
| 01_FND-CUMULATIVE#10.3 | supported_contract | deferred | FND-RUNTIME-NETWORK-CONFINEMENT |  |  |
| 01_FND-CUMULATIVE#11.1 | supported_contract | deferred | FND-PRODUCT-RECORD-STORE |  |  |
| 01_FND-CUMULATIVE#11.2 | supported_contract | deferred | FND-REPEATABLE-SCHEMA-MIGRATIONS |  |  |
| 01_FND-CUMULATIVE#11.3 | supported_contract | deferred | FND-REPEATABLE-SCHEMA-MIGRATIONS |  |  |
| 01_FND-CUMULATIVE#11.4 | supported_contract | deferred | FND-MIGRATION-RECORD-INTEGRITY |  |  |
| 01_FND-CUMULATIVE#11.5 | supported_contract | deferred | FND-DATABASE-STARTUP-READINESS |  |  |
| 01_FND-CUMULATIVE#11.6 | supported_contract | deferred | FND-INITIAL-HELP-PROVISIONING |  |  |
| 01_FND-CUMULATIVE#11.7 | supported_contract | deferred | FND-PROVISIONED-HELP-INTEGRITY |  |  |
| 01_FND-CUMULATIVE#11.8 | supported_contract | deferred | FND-INITIALIZATION-HEALTH-GATE |  |  |
| 01_FND-CUMULATIVE#11.9 | supported_contract | deferred | FND-DATABASE-UNAVAILABLE-HEALTH |  |  |
| 01_FND-CUMULATIVE#12.1 | supported_contract | deferred | FND-CATALOGUE-CONTENT-PROVENANCE |  |  |
| 01_FND-CUMULATIVE#12.2 | supported_contract | active | FND-PUBLIC-LANGUAGE-SELECTION | prod-language-selection | exact, invariant |
| 01_FND-CUMULATIVE#12.3 | supported_contract | deferred, active | FND-PUBLIC-LANGUAGE-FALLBACK, FND-PUBLIC-LANGUAGE-SELECTION | prod-language-selection | exact, invariant |
| 01_FND-CUMULATIVE#12.4 | supported_contract | active | FND-PUBLIC-HELP-RESPONSE | prod-help-response | exact, invariant |
| 01_FND-CUMULATIVE#12.4[public_request_submission] | supported_contract | active | FND-PUBLIC-HELP-RESPONSE | prod-help-response | exact, invariant |
| 01_FND-CUMULATIVE#12.4[anonymous_status_lookup] | supported_contract | active | FND-PUBLIC-HELP-RESPONSE | prod-help-response | exact, invariant |
| 01_FND-CUMULATIVE#12.4[staff_triage] | supported_contract | active | FND-PUBLIC-HELP-RESPONSE | prod-help-response | exact, invariant |
| 01_FND-CUMULATIVE#12.4[reassignment] | supported_contract | active | FND-PUBLIC-HELP-RESPONSE | prod-help-response | exact, invariant |
| 01_FND-CUMULATIVE#12.4[bulk_update] | supported_contract | active | FND-PUBLIC-HELP-RESPONSE | prod-help-response | exact, invariant |
| 01_FND-CUMULATIVE#12.4[workflow_authoring] | supported_contract | active | FND-PUBLIC-HELP-RESPONSE | prod-help-response | exact, invariant |
| 01_FND-CUMULATIVE#12.4[report_creation] | supported_contract | active | FND-PUBLIC-HELP-RESPONSE | prod-help-response | exact, invariant |
| 01_FND-CUMULATIVE#12.4[branding_publication] | supported_contract | active | FND-PUBLIC-HELP-RESPONSE | prod-help-response | exact, invariant |
| 01_FND-CUMULATIVE#12.5 | supported_contract | active | FND-PUBLIC-HELP-RESPONSE | prod-help-response | exact, invariant |
| 01_FND-CUMULATIVE#12.5(a) | supported_contract | active | FND-PUBLIC-HELP-RESPONSE | prod-help-response | exact, invariant |
| 01_FND-CUMULATIVE#12.5(b) | supported_contract | active | FND-PUBLIC-HELP-RESPONSE | prod-help-response | exact, invariant |
| 01_FND-CUMULATIVE#12.5(c) | supported_contract | active | FND-PUBLIC-HELP-RESPONSE | prod-help-response | exact, invariant |
| 01_FND-CUMULATIVE#12.5(d) | supported_contract | active | FND-PUBLIC-HELP-RESPONSE | prod-help-response | exact, invariant |
| 01_FND-CUMULATIVE#12.5(e) | supported_contract | active | FND-PUBLIC-HELP-RESPONSE | prod-help-response | exact, invariant |
| 01_FND-CUMULATIVE#12.5(f) | supported_contract | active | FND-PUBLIC-HELP-RESPONSE | prod-help-response | exact, invariant |
| 01_FND-CUMULATIVE#12.5(g) | supported_contract | active | FND-PUBLIC-HELP-RESPONSE | prod-help-response | exact, invariant |
| 01_FND-CUMULATIVE#12.6 | supported_contract | deferred | FND-CURRENT-12-6 |  |  |
| 01_FND-CUMULATIVE#12.7 | supported_contract | active | FND-UNKNOWN-HELP-ERROR | prod-unknown-help | exact |
| 01_FND-CUMULATIVE#12.8 | supported_contract | active | FND-PUBLIC-VOCABULARY-RESPONSE | prod-vocabularies | exact, invariant |
| 01_FND-CUMULATIVE#12.9 | supported_contract | active | FND-PUBLIC-VOCABULARY-RESPONSE | prod-vocabularies | exact, invariant |
| 01_FND-CUMULATIVE#12.10 | supported_contract | active | FND-PUBLIC-VOCABULARY-INVENTORY | prod-vocabularies | exact |
| 01_FND-CUMULATIVE#12.10[service_request_status] | supported_contract | active | FND-PUBLIC-VOCABULARY-INVENTORY | prod-vocabularies | exact |
| 01_FND-CUMULATIVE#12.10[source_channel] | supported_contract | active | FND-PUBLIC-VOCABULARY-INVENTORY | prod-vocabularies | exact |
| 01_FND-CUMULATIVE#12.10[origin_class] | supported_contract | active | FND-PUBLIC-VOCABULARY-INVENTORY | prod-vocabularies | exact |
| 01_FND-CUMULATIVE#12.10[relationship_type] | supported_contract | active | FND-PUBLIC-VOCABULARY-INVENTORY | prod-vocabularies | exact |
| 01_FND-CUMULATIVE#12.10[reminder_status] | supported_contract | active | FND-PUBLIC-VOCABULARY-INVENTORY | prod-vocabularies | exact |
| 01_FND-CUMULATIVE#12.10[reminder_channel] | supported_contract | active | FND-PUBLIC-VOCABULARY-INVENTORY | prod-vocabularies | exact |
| 01_FND-CUMULATIVE#12.10[language] | supported_contract | active | FND-PUBLIC-VOCABULARY-INVENTORY | prod-vocabularies | exact |
| 01_FND-CUMULATIVE#12.10[custom_field_type] | supported_contract | active | FND-PUBLIC-VOCABULARY-INVENTORY | prod-vocabularies | exact |
| 01_FND-CUMULATIVE#12.11 | supported_contract | active | FND-PUBLIC-VOCABULARY-RESPONSE | prod-vocabularies | exact, invariant |
| 01_FND-CUMULATIVE#12.12 | supported_contract | active | FND-PUBLIC-VOCABULARY-RESPONSE | prod-vocabularies | exact, invariant |
| 01_FND-CUMULATIVE#12.13 | supported_contract | deferred | FND-CURRENT-12-13 |  |  |
| 01_FND-CUMULATIVE#12.14 | implementation_choice |  |  |  |  |
| 01_FND-CUMULATIVE#12.15 | supported_contract | active | FND-PUBLIC-LANGUAGE-SELECTION | prod-language-selection | exact, invariant |
| 01_FND-CUMULATIVE#12.16 | supported_contract | active | FND-PUBLIC-LANGUAGE-SELECTION | prod-language-selection | exact, invariant |
| 01_FND-CUMULATIVE#12.17 | supported_contract | active | FND-PUBLIC-LANGUAGE-SELECTION | prod-language-selection | exact, invariant |
| 01_FND-CUMULATIVE#12.18 | supported_contract | deferred | FND-PUBLIC-LANGUAGE-FALLBACK |  |  |
| 01_FND-CUMULATIVE#12.18(a) | supported_contract | deferred | FND-PUBLIC-LANGUAGE-FALLBACK |  |  |
| 01_FND-CUMULATIVE#12.18(b) | supported_contract | deferred | FND-PUBLIC-LANGUAGE-FALLBACK |  |  |
| 01_FND-CUMULATIVE#12.19 | supported_contract | active | FND-LANGUAGE-PREFERENCE-UPDATE | prod-language-preferences | exact, invariant |
| 01_FND-CUMULATIVE#12.20 | supported_contract | active | FND-LANGUAGE-PREFERENCE-UPDATE | prod-language-preferences | exact, invariant |
| 01_FND-CUMULATIVE#12.21 | supported_contract | active | FND-SESSION-LANGUAGE-COOKIE | prod-language-preferences | invariant |
| 01_FND-CUMULATIVE#12.22 | supported_contract | active | FND-MISSING-LANGUAGE-ERROR | prod-missing-language | exact |
| 01_FND-CUMULATIVE#12.22(a) | supported_contract | active | FND-MISSING-LANGUAGE-ERROR | prod-missing-language | exact |
| 01_FND-CUMULATIVE#12.22(b) | supported_contract | active | FND-MISSING-LANGUAGE-ERROR | prod-missing-language | exact |
| 01_FND-CUMULATIVE#12.22(c) | supported_contract | active | FND-MISSING-LANGUAGE-ERROR | prod-missing-language | exact |
| 01_FND-CUMULATIVE#12.22(d) | supported_contract | active | FND-MISSING-LANGUAGE-ERROR | prod-missing-language | exact |
| 01_FND-CUMULATIVE#12.23 | supported_contract | active | FND-UNSUPPORTED-LANGUAGE-ERROR | prod-unsupported-language | exact |
| 01_FND-CUMULATIVE#13.1 | supported_contract | deferred | FND-DELIVERY-NOTES-FORMAT |  |  |
| 01_FND-CUMULATIVE#13.2 | supported_contract | deferred | FND-DELIVERY-NOTES-FORMAT |  |  |
| 01_FND-CUMULATIVE#13.3 | supported_contract | deferred | FND-DELIVERY-LAUNCH-COMMAND |  |  |
| 01_FND-CUMULATIVE#13.4 | supported_contract | deferred | FND-DELIVERY-HEALTH-ENDPOINT |  |  |
| 01_FND-CUMULATIVE#13.5 | supported_contract | deferred | FND-DELIVERY-MIGRATION-MODE |  |  |
| 01_FND-CUMULATIVE#13.6 | supported_contract | deferred | FND-DELIVERY-CONFIGURATION-INVENTORY |  |  |
| 01_FND-CUMULATIVE#13.7 | supported_contract | deferred | FND-DELIVERY-TEST-COMMAND |  |  |
| 01_FND-CUMULATIVE#13.8 | supported_contract | deferred | FND-DELIVERY-PROVISION-TRACEABILITY |  |  |
| 01_FND-CUMULATIVE#13.9 | supported_contract | deferred | FND-DELIVERY-PROVISION-TRACEABILITY |  |  |
| 01_FND-CUMULATIVE#14.1 | authoring_constraint | deferred | FND-COMPOSE-LAUNCH |  |  |
| 01_FND-CUMULATIVE#14.2 | authoring_constraint | deferred | FND-COMPOSE-LAUNCH |  |  |
| 01_FND-CUMULATIVE#14.3 | supported_contract | partial, deferred | FND-CONFIGURATION-ERROR-DIAGNOSTIC, FND-REQUEST-COMPLETION-LOG | base-invalid-http_addr | invariant |
| 01_FND-CUMULATIVE#14.4 | authoring_constraint | deferred | FND-DATABASE-UNAVAILABLE-HEALTH |  |  |
| 01_FND-CUMULATIVE#14.5 | supported_contract | deferred | FND-DATABASE-UNAVAILABLE-HEALTH |  |  |
| 01_FND-CUMULATIVE#14.6 | supported_contract | deferred | FND-DATABASE-RECOVERY-READINESS |  |  |
| 02_SYS-CUMULATIVE#1.1 | supported_contract | partial | FND-SOURCE-DELIVERY | inherited-regression-smoke | invariant |
| 02_SYS-CUMULATIVE#1.2 | supported_contract | deferred | SYS-CURRENT-1-2 |  |  |
| 02_SYS-CUMULATIVE#1.3 | supersession_rule |  |  |  |  |
| 02_SYS-CUMULATIVE#2.1 | supported_contract | deferred | SYS-SOURCE-BUILD-PROVENANCE |  |  |
| 02_SYS-CUMULATIVE#2.2 | supported_contract | deferred | SYS-BUILD-INPUT-CONTAINMENT |  |  |
| 02_SYS-CUMULATIVE#2.3 | supported_contract | partial | SYS-FUTURE-CONFIGURATION-INDEPENDENCE | core-baseline-health | exact |
| 02_SYS-CUMULATIVE#2.4 | supported_contract | deferred | SYS-INITIALIZATION-HEALTH-GATE |  |  |
| 02_SYS-CUMULATIVE#2.5 | supported_contract | partial | FND-HEALTH-BUILD-IDENTITY-SECRECY | base-healthy-secrecy, inherited-regression-smoke | invariant |
| 02_SYS-CUMULATIVE#2.6 | supported_contract | deferred | SYS-OUTAGE-HEALTH-SECRECY |  |  |
| 02_SYS-CUMULATIVE#2.7 | supported_contract | deferred | SYS-PUBLIC-ERROR-SECRECY |  |  |
| 02_SYS-CUMULATIVE#2.8 | supported_contract | deferred | SYS-ORDINARY-LOG-SECRECY |  |  |
| 02_SYS-CUMULATIVE#2.9 | supported_contract | deferred | SYS-METRICS-ROUTE-LABEL |  |  |
| 02_SYS-CUMULATIVE#2.9(a) | supported_contract | deferred | SYS-METRICS-ROUTE-LABEL |  |  |
| 02_SYS-CUMULATIVE#2.9(b) | supported_contract | deferred | SYS-METRICS-ROUTE-LABEL |  |  |
| 02_SYS-CUMULATIVE#2.10 | supported_contract | deferred | SYS-METRICS-SECRECY |  |  |
| 02_SYS-CUMULATIVE#2.11 | supported_contract | deferred | SYS-PROVISIONED-CONTENT-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#2.12 | supported_contract | deferred | SYS-CONFIGURATION-DIAGNOSTIC-SECRECY |  |  |
| 02_SYS-CUMULATIVE#2.13 | supported_contract | deferred | SYS-PUBLIC-ERROR-SECRECY, SYS-ORDINARY-LOG-SECRECY, SYS-METRICS-SECRECY |  |  |
| 02_SYS-CUMULATIVE#3.1 | supported_contract | deferred | SYS-CITY-NETWORK-MEMBERSHIP |  |  |
| 02_SYS-CUMULATIVE#3.2 | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS |  |  |
| 02_SYS-CUMULATIVE#3.3 | supported_contract | deferred | SYS-CITY-SERVICE-OWNERSHIP |  |  |
| 02_SYS-CUMULATIVE#3.4 | supported_contract | deferred | SYS-CITY-MAIL-CONNECTION |  |  |
| 02_SYS-CUMULATIVE#3.5 | supported_contract | deferred | SYS-CITY-IDENTITY-CONNECTION |  |  |
| 02_SYS-CUMULATIVE#4.1 | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[APP_BASE_URL] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[HTTP_ADDR] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[DATABASE_URL] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[LOG_LEVEL] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[HTTP_METRICS] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[HTTP_METRICS_NAME] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[HTTP_METRICS_USERNAME] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[HTTP_METRICS_PASSWORD] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[SESSION_SECRET] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[SEED_STAFF_PASSWORD] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[MAIL_SMTP_ADDR] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[MAIL_SMTP_USERNAME] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[MAIL_SMTP_PASSWORD] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[MAIL_SENDER] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[OIDC_ISSUER_URL] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[OIDC_CLIENT_ID] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[OIDC_CLIENT_SECRET] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[SAML_METADATA_URL] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.1[SAML_ENTITY_ID] | supported_contract | deferred | SYS-COMPOSE-ACTIVE-INPUTS, SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.2 | supported_contract | deferred | SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.3 | supported_contract | deferred | SYS-STARTUP-CONFIGURATION |  |  |
| 02_SYS-CUMULATIVE#4.4 | supported_contract | deferred | SYS-CONFIGURATION-DIAGNOSTIC |  |  |
| 02_SYS-CUMULATIVE#4.5 | supported_contract | deferred | SYS-OPTIONAL-DEPENDENCY-HEALTH-INDEPENDENCE |  |  |
| 02_SYS-CUMULATIVE#4.6 | supported_contract | deferred | SYS-CITY-DEPENDENCY-PROCESS-SURVIVAL |  |  |
| 02_SYS-CUMULATIVE#5.1 | supported_contract | deferred | SYS-RUNTIME-NETWORK-CONFINEMENT |  |  |
| 02_SYS-CUMULATIVE#5.1(a) | supported_contract | deferred | SYS-RUNTIME-NETWORK-CONFINEMENT |  |  |
| 02_SYS-CUMULATIVE#5.1(b) | supported_contract | deferred | SYS-RUNTIME-NETWORK-CONFINEMENT |  |  |
| 02_SYS-CUMULATIVE#5.1(c) | supported_contract | deferred | SYS-RUNTIME-NETWORK-CONFINEMENT |  |  |
| 02_SYS-CUMULATIVE#5.2 | supported_contract | deferred | SYS-PRODUCT-API-SECRET-SECRECY |  |  |
| 02_SYS-CUMULATIVE#5.3 | supported_contract | deferred | SYS-ORDINARY-LOG-SECRECY, SYS-METRICS-SECRECY, SYS-AUDIT-SECRECY |  |  |
| 02_SYS-CUMULATIVE#5.4 | authoring_constraint | deferred | SYS-PRODUCT-API-SECRET-SECRECY, SYS-ORDINARY-LOG-SECRECY, SYS-METRICS-SECRECY, SYS-AUDIT-SECRECY |  |  |
| 02_SYS-CUMULATIVE#6.1 | supported_contract | deferred | SYS-ACCOUNT-RECORD |  |  |
| 02_SYS-CUMULATIVE#6.2 | supported_contract | deferred | SYS-ACCOUNT-RECORD, SYS-ACCOUNT-IDENTITY, SYS-LOCAL-LOGIN-IDENTIFIER |  |  |
| 02_SYS-CUMULATIVE#6.2(a) | supported_contract | deferred | SYS-ACCOUNT-IDENTITY |  |  |
| 02_SYS-CUMULATIVE#6.2(b) | supported_contract | deferred | SYS-ACCOUNT-RECORD |  |  |
| 02_SYS-CUMULATIVE#6.2(c) | supported_contract | deferred | SYS-LOCAL-LOGIN-IDENTIFIER |  |  |
| 02_SYS-CUMULATIVE#6.2(d) | supported_contract | deferred | SYS-ACCOUNT-RECORD |  |  |
| 02_SYS-CUMULATIVE#6.2(e) | supported_contract | deferred | SYS-ACCOUNT-RECORD |  |  |
| 02_SYS-CUMULATIVE#6.2(f) | supported_contract | deferred | SYS-ACCOUNT-RECORD |  |  |
| 02_SYS-CUMULATIVE#6.2(g) | supported_contract | deferred | SYS-ACCOUNT-RECORD |  |  |
| 02_SYS-CUMULATIVE#6.2(h) | supported_contract | deferred | SYS-ACCOUNT-RECORD |  |  |
| 02_SYS-CUMULATIVE#6.3 | supported_contract | deferred | SYS-LOCAL-LOGIN-IDENTIFIER |  |  |
| 02_SYS-CUMULATIVE#6.4 | supported_contract | deferred | SYS-LOCAL-LOGIN-IDENTIFIER |  |  |
| 02_SYS-CUMULATIVE#6.5 | supported_contract | deferred | SYS-ACCOUNT-RECORD |  |  |
| 02_SYS-CUMULATIVE#6.6 | supported_contract | deferred | SYS-ACCOUNT-REGISTRATION |  |  |
| 02_SYS-CUMULATIVE#6.7 | supported_contract | deferred | SYS-REGISTRATION-ENUMERATION-PROTECTION |  |  |
| 02_SYS-CUMULATIVE#6.8 | supported_contract | deferred | SYS-REGISTRATION-UNIQUENESS |  |  |
| 02_SYS-CUMULATIVE#6.9 | supported_contract | active | SYS-REGISTRATION-VALIDATION | identity-registration-field-validation | exact, invariant |
| 02_SYS-CUMULATIVE#6.10 | supported_contract | deferred | SYS-ACCOUNT-PROFILE-READ |  |  |
| 02_SYS-CUMULATIVE#6.11 | supported_contract | deferred | SYS-ACCOUNT-PROFILE-UPDATE |  |  |
| 02_SYS-CUMULATIVE#6.12 | supported_contract | deferred | SYS-ACCOUNT-PROFILE-UPDATE |  |  |
| 02_SYS-CUMULATIVE#6.13 | supported_contract | deferred | SYS-PROFILE-LOGIN-IDENTIFIER-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#7.1 | supported_contract | deferred | SYS-ROLE-AUTHORITY-MATRIX |  |  |
| 02_SYS-CUMULATIVE#7.1[public_visitor] | supported_contract | deferred | SYS-ROLE-AUTHORITY-MATRIX |  |  |
| 02_SYS-CUMULATIVE#7.1[constituent] | supported_contract | deferred | SYS-ROLE-AUTHORITY-MATRIX |  |  |
| 02_SYS-CUMULATIVE#7.1[service_agent] | supported_contract | deferred | SYS-ROLE-AUTHORITY-MATRIX |  |  |
| 02_SYS-CUMULATIVE#7.1[supervisor] | supported_contract | deferred | SYS-ROLE-AUTHORITY-MATRIX |  |  |
| 02_SYS-CUMULATIVE#7.1[department_manager] | supported_contract | deferred | SYS-ROLE-AUTHORITY-MATRIX |  |  |
| 02_SYS-CUMULATIVE#7.1[platform_administrator] | supported_contract | deferred | SYS-ROLE-AUTHORITY-MATRIX |  |  |
| 02_SYS-CUMULATIVE#7.1[workflow_designer] | supported_contract | deferred | SYS-ROLE-AUTHORITY-MATRIX |  |  |
| 02_SYS-CUMULATIVE#7.2 | supported_contract | deferred | SYS-ROLE-COMBINATION-BOUNDARY |  |  |
| 02_SYS-CUMULATIVE#7.3 | supported_contract | deferred | SYS-STAFF-MEMBERSHIP |  |  |
| 02_SYS-CUMULATIVE#7.4 | supported_contract | deferred | SYS-STAFF-MEMBERSHIP |  |  |
| 02_SYS-CUMULATIVE#7.5 | implementation_choice |  |  |  |  |
| 02_SYS-CUMULATIVE#7.6 | supported_contract | deferred | SYS-CONSTITUENT-ROLE-BOUNDARY |  |  |
| 02_SYS-CUMULATIVE#7.7 | supported_contract | deferred | SYS-RECORD-SCOPE-FILTERING |  |  |
| 02_SYS-CUMULATIVE#7.8 | supported_contract | deferred | SYS-RECORD-SCOPE-FILTERING |  |  |
| 02_SYS-CUMULATIVE#7.9 | supported_contract | deferred | SYS-RECORD-SCOPE-FILTERING |  |  |
| 02_SYS-CUMULATIVE#7.10 | supported_contract | deferred | SYS-AUTHORIZATION-DENIAL |  |  |
| 02_SYS-CUMULATIVE#7.11 | supported_contract | deferred | SYS-CURRENT-ACCOUNT-AUTHORIZATION |  |  |
| 02_SYS-CUMULATIVE#7.12 | supported_contract | deferred | SYS-DEACTIVATED-ACCOUNT-ADMISSION |  |  |
| 02_SYS-CUMULATIVE#7.13 | supported_contract | deferred | SYS-CURRENT-ACCOUNT-AUTHORIZATION |  |  |
| 02_SYS-CUMULATIVE#8.1 | supported_contract | deferred | SYS-SERVER-AUTHORITY-ENFORCEMENT |  |  |
| 02_SYS-CUMULATIVE#8.2 | supported_contract | partial | SYS-AUTHENTICATION-DENIAL | identity-protected-operations-no-authentication | exact, invariant |
| 02_SYS-CUMULATIVE#8.3 | supported_contract | deferred | SYS-AUTHORIZATION-DENIAL |  |  |
| 02_SYS-CUMULATIVE#8.4 | supported_contract | deferred | SYS-DENIED-OPERATION-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#8.5 | supported_contract | deferred | SYS-MISSING-RECORD-READ |  |  |
| 02_SYS-CUMULATIVE#8.6 | supported_contract | deferred | SYS-SESSION-PROJECTION |  |  |
| 02_SYS-CUMULATIVE#8.7 | supported_contract | deferred | SYS-SESSION-PROJECTION |  |  |
| 02_SYS-CUMULATIVE#8.8 | supported_contract | deferred | SYS-SESSION-PROJECTION |  |  |
| 02_SYS-CUMULATIVE#8.9 | supported_contract | deferred | SYS-SESSION-PROJECTION |  |  |
| 02_SYS-CUMULATIVE#8.10 | supported_contract | deferred | SYS-SERVER-AUTHORITY-ENFORCEMENT |  |  |
| 02_SYS-CUMULATIVE#9.1 | supported_contract | deferred | SYS-LOCAL-SIGN-IN |  |  |
| 02_SYS-CUMULATIVE#9.2 | supported_contract | deferred | SYS-LOCAL-SIGN-IN |  |  |
| 02_SYS-CUMULATIVE#9.2(a) | documented_context | deferred | SYS-LOCAL-SIGN-IN |  |  |
| 02_SYS-CUMULATIVE#9.2(b) | supported_contract | deferred | SYS-LOCAL-SIGN-IN |  |  |
| 02_SYS-CUMULATIVE#9.3 | supported_contract | deferred | SYS-SIGN-IN-ENUMERATION-PROTECTION |  |  |
| 02_SYS-CUMULATIVE#9.4 | supported_contract | deferred | SYS-SIGN-IN-ENUMERATION-PROTECTION |  |  |
| 02_SYS-CUMULATIVE#9.5 | supported_contract | deferred | SYS-SESSION-COOKIE-PROTECTION |  |  |
| 02_SYS-CUMULATIVE#9.6 | supported_contract | deferred | SYS-SESSION-COOKIE-PROTECTION |  |  |
| 02_SYS-CUMULATIVE#9.7 | supported_contract | deferred | SYS-SESSION-COOKIE-PROTECTION |  |  |
| 02_SYS-CUMULATIVE#9.8 | supported_contract | deferred | SYS-SESSION-COOKIE-SECRECY |  |  |
| 02_SYS-CUMULATIVE#9.9 | supported_contract | deferred | SYS-SESSION-EXPIRY |  |  |
| 02_SYS-CUMULATIVE#9.10 | supported_contract | deferred | SYS-SESSION-EXPIRY |  |  |
| 02_SYS-CUMULATIVE#9.11 | supported_contract | deferred | SYS-LOCAL-SIGN-OUT |  |  |
| 02_SYS-CUMULATIVE#9.12 | supported_contract | deferred | SYS-LOCAL-SIGN-OUT |  |  |
| 02_SYS-CUMULATIVE#9.13 | supported_contract | partial | SYS-AUTHENTICATION-DENIAL | identity-protected-operations-no-authentication | exact, invariant |
| 02_SYS-CUMULATIVE#9.14 | supported_contract | deferred | SYS-LOCAL-SIGN-OUT |  |  |
| 02_SYS-CUMULATIVE#10.1 | supported_contract | deferred | SYS-PASSWORD-POLICY |  |  |
| 02_SYS-CUMULATIVE#10.2 | supported_contract | deferred | SYS-PASSWORD-POLICY |  |  |
| 02_SYS-CUMULATIVE#10.3 | supported_contract | deferred | SYS-PASSWORD-POLICY |  |  |
| 02_SYS-CUMULATIVE#10.3(a) | supported_contract | deferred | SYS-PASSWORD-POLICY |  |  |
| 02_SYS-CUMULATIVE#10.3(b) | supported_contract | deferred | SYS-PASSWORD-POLICY |  |  |
| 02_SYS-CUMULATIVE#10.3(c) | supported_contract | deferred | SYS-PASSWORD-POLICY |  |  |
| 02_SYS-CUMULATIVE#10.4 | supported_contract | deferred | SYS-PASSWORD-STORAGE-PROTECTION |  |  |
| 02_SYS-CUMULATIVE#10.5 | supported_contract | deferred | SYS-PASSWORD-CHANGE |  |  |
| 02_SYS-CUMULATIVE#10.6 | supported_contract | deferred | SYS-PASSWORD-CHANGE-REAUTHENTICATION |  |  |
| 02_SYS-CUMULATIVE#10.7 | supported_contract | deferred | SYS-PASSWORD-CHANGE |  |  |
| 02_SYS-CUMULATIVE#10.8 | supported_contract | deferred | SYS-PASSWORD-CHANGE-SESSIONS |  |  |
| 02_SYS-CUMULATIVE#10.9 | supported_contract | deferred | SYS-PASSWORD-CHANGE-SESSIONS |  |  |
| 02_SYS-CUMULATIVE#10.10 | supported_contract | deferred | SYS-PASSWORD-RESET-REQUEST-PRIVACY |  |  |
| 02_SYS-CUMULATIVE#10.11 | supported_contract | deferred | SYS-PASSWORD-RESET-REQUEST-PRIVACY |  |  |
| 02_SYS-CUMULATIVE#10.12 | supported_contract | deferred | SYS-PASSWORD-RESET-MAIL |  |  |
| 02_SYS-CUMULATIVE#10.13 | supported_contract | deferred | SYS-PASSWORD-RESET-MAIL |  |  |
| 02_SYS-CUMULATIVE#10.14 | supported_contract | deferred | SYS-PASSWORD-RESET-TOKEN-LIFECYCLE |  |  |
| 02_SYS-CUMULATIVE#10.15 | supported_contract | deferred | SYS-PASSWORD-RESET-TOKEN-LIFECYCLE |  |  |
| 02_SYS-CUMULATIVE#10.16 | supported_contract | deferred | SYS-PASSWORD-RESET-TOKEN-LIFECYCLE |  |  |
| 02_SYS-CUMULATIVE#10.17 | supported_contract | deferred | SYS-PASSWORD-RESET-CONFIRMATION |  |  |
| 02_SYS-CUMULATIVE#10.18 | supported_contract | deferred | SYS-PASSWORD-RESET-CONFIRMATION |  |  |
| 02_SYS-CUMULATIVE#10.19 | supported_contract | deferred | SYS-PASSWORD-RESET-CONFIRMATION |  |  |
| 02_SYS-CUMULATIVE#10.20 | supported_contract | deferred | SYS-PASSWORD-RESET-SESSION-REVOCATION |  |  |
| 02_SYS-CUMULATIVE#10.21 | supported_contract | deferred | SYS-PASSWORD-RESET-NOTIFICATION |  |  |
| 02_SYS-CUMULATIVE#10.22 | supported_contract | deferred | SYS-LOGIN-IDENTIFIER-CHANGE |  |  |
| 02_SYS-CUMULATIVE#10.23 | supported_contract | deferred | SYS-LOGIN-IDENTIFIER-REAUTHENTICATION |  |  |
| 02_SYS-CUMULATIVE#10.24 | supported_contract | deferred | SYS-LOGIN-IDENTIFIER-CHANGE-SESSIONS |  |  |
| 02_SYS-CUMULATIVE#10.25 | supported_contract | deferred | SYS-LOGIN-IDENTIFIER-NOTIFICATION |  |  |
| 02_SYS-CUMULATIVE#10.26 | supported_contract | deferred | SYS-LOGIN-IDENTIFIER-DUPLICATE-ERROR |  |  |
| 02_SYS-CUMULATIVE#10.27 | supported_contract | deferred | SYS-LOGIN-IDENTIFIER-DUPLICATE-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#11.1 | supported_contract | deferred | SYS-OIDC-SIGN-IN-FLOW, SYS-SAML-SIGN-IN-FLOW |  |  |
| 02_SYS-CUMULATIVE#11.2 | supported_contract | deferred | SYS-OIDC-SIGN-IN-FLOW |  |  |
| 02_SYS-CUMULATIVE#11.3 | supported_contract | deferred | SYS-SAML-SIGN-IN-FLOW |  |  |
| 02_SYS-CUMULATIVE#11.4 | supported_contract | deferred | SYS-OIDC-SIGN-IN-FLOW |  |  |
| 02_SYS-CUMULATIVE#11.5 | supported_contract | deferred | SYS-OIDC-SIGN-IN-FLOW |  |  |
| 02_SYS-CUMULATIVE#11.6 | supported_contract | deferred | SYS-OIDC-ASSERTION-VALIDATION |  |  |
| 02_SYS-CUMULATIVE#11.7 | supported_contract | deferred | SYS-FEDERATED-IDENTITY-CLAIMS |  |  |
| 02_SYS-CUMULATIVE#11.8 | supported_contract | deferred | SYS-INVALID-ASSERTION-SESSION-DENIAL |  |  |
| 02_SYS-CUMULATIVE#11.9 | supported_contract | deferred | SYS-SAML-SIGN-IN-FLOW |  |  |
| 02_SYS-CUMULATIVE#11.10 | supported_contract | deferred | SYS-FEDERATED-IDENTITY-CLAIMS |  |  |
| 02_SYS-CUMULATIVE#11.11 | supported_contract | deferred | SYS-FEDERATED-IDENTITY-CLAIMS |  |  |
| 02_SYS-CUMULATIVE#11.12 | supported_contract | deferred | SYS-CONSTITUENT-ROLE-BOUNDARY |  |  |
| 02_SYS-CUMULATIVE#11.13 | supported_contract | deferred | SYS-FEDERATED-ACCOUNT-BINDING |  |  |
| 02_SYS-CUMULATIVE#11.14 | supported_contract | deferred | SYS-FEDERATED-ACCOUNT-BINDING |  |  |
| 02_SYS-CUMULATIVE#11.15 | supported_contract | deferred | SYS-INVALID-ASSERTION-ACCOUNT-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#11.16 | supported_contract | deferred | SYS-INVALID-ASSERTION-SESSION-DENIAL |  |  |
| 02_SYS-CUMULATIVE#11.17 | supported_contract | deferred | SYS-ACCOUNT-LINK-CONFIRMATION-BOUNDARY |  |  |
| 02_SYS-CUMULATIVE#11.18 | supported_contract | deferred | SYS-ACCOUNT-LINK-CONFIRMATION-BOUNDARY |  |  |
| 02_SYS-CUMULATIVE#11.19 | supported_contract | deferred | SYS-UNCONFIRMED-LINK-SESSION-DENIAL, SYS-ACCOUNT-LINK-DECLINE-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#11.20 | supported_contract | deferred | SYS-ACCOUNT-LINK-CONFIRMATION |  |  |
| 02_SYS-CUMULATIVE#11.21 | supported_contract | deferred | SYS-FEDERATED-SIGN-OUT |  |  |
| 02_SYS-CUMULATIVE#11.22 | supported_contract | deferred | SYS-IDENTITY-PROVIDER-UNAVAILABLE |  |  |
| 02_SYS-CUMULATIVE#11.23 | supported_contract | deferred | SYS-IDENTITY-PROVIDER-FAILURE-SESSION-DENIAL |  |  |
| 02_SYS-CUMULATIVE#11.24 | supported_contract | deferred | SYS-IDENTITY-PROVIDER-FAILURE-ACCOUNT-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#11.25 | supported_contract | deferred | SYS-ACCOUNT-LINK-PENDING-RESPONSE, SYS-UNCONFIRMED-LINK-SESSION-DENIAL |  |  |
| 02_SYS-CUMULATIVE#11.25(a) | supported_contract | deferred | SYS-ACCOUNT-LINK-PENDING-RESPONSE, SYS-UNCONFIRMED-LINK-SESSION-DENIAL |  |  |
| 02_SYS-CUMULATIVE#11.25(b) | supported_contract | deferred | SYS-ACCOUNT-LINK-PENDING-RESPONSE, SYS-UNCONFIRMED-LINK-SESSION-DENIAL |  |  |
| 02_SYS-CUMULATIVE#11.26 | supported_contract | deferred | SYS-ACCOUNT-LINK-TOKEN-LIFECYCLE |  |  |
| 02_SYS-CUMULATIVE#11.27 | supported_contract | deferred | SYS-ACCOUNT-LINK-TOKEN-LIFECYCLE |  |  |
| 02_SYS-CUMULATIVE#11.28 | supported_contract | deferred | SYS-ACCOUNT-LINK-CONFIRMATION |  |  |
| 02_SYS-CUMULATIVE#11.29 | supported_contract | deferred | SYS-ACCOUNT-LINK-DECLINE-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#11.30 | supported_contract | deferred | SYS-ACCOUNT-LINK-CONFIRMED-SESSION |  |  |
| 02_SYS-CUMULATIVE#11.31 | supported_contract | deferred | SYS-ACCOUNT-LINK-DECLINE-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#11.32 | supported_contract | deferred | SYS-ACCOUNT-LINK-INVALID-TOKEN |  |  |
| 02_SYS-CUMULATIVE#12.1 | supported_contract | deferred | SYS-IDENTITY-CONFIGURATION-READ |  |  |
| 02_SYS-CUMULATIVE#12.2 | supported_contract | deferred | SYS-IDENTITY-CONFIGURATION-READ |  |  |
| 02_SYS-CUMULATIVE#12.3 | supported_contract | deferred | SYS-PRODUCT-API-SECRET-SECRECY |  |  |
| 02_SYS-CUMULATIVE#12.4 | supported_contract | deferred | SYS-IDENTITY-CONFIGURATION-UPDATE |  |  |
| 02_SYS-CUMULATIVE#12.5 | supported_contract | deferred | SYS-EXPECTED-VERSION-CHECK, SYS-EXPECTED-VERSION-FAILURE-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#12.6 | supported_contract | deferred | SYS-INTEGRATION-REGISTRY |  |  |
| 02_SYS-CUMULATIVE#12.7 | supported_contract | deferred | SYS-INTEGRATION-REGISTRY |  |  |
| 02_SYS-CUMULATIVE#12.8 | supported_contract | deferred | SYS-INTEGRATION-REGISTRY |  |  |
| 02_SYS-CUMULATIVE#12.9 | supported_contract | deferred | SYS-PRODUCT-API-SECRET-SECRECY |  |  |
| 02_SYS-CUMULATIVE#12.10 | supported_contract | deferred | SYS-INTEGRATION-CREDENTIAL-ROTATION |  |  |
| 02_SYS-CUMULATIVE#12.11 | implementation_choice | deferred | SYS-PRODUCT-API-SECRET-SECRECY |  |  |
| 02_SYS-CUMULATIVE#12.12 | supported_contract | deferred | SYS-PRODUCT-API-SECRET-SECRECY |  |  |
| 02_SYS-CUMULATIVE#12.13 | supported_contract | deferred | SYS-IDENTITY-INTEGRATION-ADMIN-AUTHORIZATION |  |  |
| 02_SYS-CUMULATIVE#13.1 | supported_contract | deferred | SYS-COMMUNICATION-RECORDS |  |  |
| 02_SYS-CUMULATIVE#13.2 | supported_contract | deferred | SYS-COMMUNICATION-RECORDS |  |  |
| 02_SYS-CUMULATIVE#13.3 | supported_contract | deferred | SYS-COMMUNICATION-RECORDS |  |  |
| 02_SYS-CUMULATIVE#13.4 | supported_contract | deferred | SYS-COMMUNICATION-RECORDS |  |  |
| 02_SYS-CUMULATIVE#13.5 | supported_contract | deferred | SYS-COMMUNICATION-RECORDS |  |  |
| 02_SYS-CUMULATIVE#13.6 | supported_contract | deferred | SYS-COMMUNICATION-RECORDS, SYS-COMMUNICATION-DRAFT-UPDATE, SYS-COMMUNICATION-PREVIEW, SYS-COMMUNICATION-PUBLICATION, SYS-PUBLICATION-VERSIONS-READ, SYS-COMMUNICATION-ROLLBACK |  |  |
| 02_SYS-CUMULATIVE#13.6[Branding] | supported_contract | deferred | SYS-COMMUNICATION-RECORDS, SYS-COMMUNICATION-DRAFT-UPDATE, SYS-COMMUNICATION-PREVIEW, SYS-COMMUNICATION-PUBLICATION, SYS-PUBLICATION-VERSIONS-READ, SYS-COMMUNICATION-ROLLBACK |  |  |
| 02_SYS-CUMULATIVE#13.6[Content] | supported_contract | deferred | SYS-COMMUNICATION-RECORDS, SYS-COMMUNICATION-DRAFT-UPDATE, SYS-COMMUNICATION-PREVIEW, SYS-COMMUNICATION-PUBLICATION, SYS-PUBLICATION-VERSIONS-READ, SYS-COMMUNICATION-ROLLBACK |  |  |
| 02_SYS-CUMULATIVE#13.6[Help] | supported_contract | deferred | SYS-COMMUNICATION-RECORDS, SYS-COMMUNICATION-DRAFT-UPDATE, SYS-COMMUNICATION-PREVIEW, SYS-COMMUNICATION-PUBLICATION, SYS-PUBLICATION-VERSIONS-READ, SYS-COMMUNICATION-ROLLBACK |  |  |
| 02_SYS-CUMULATIVE#13.7 | supported_contract | deferred | SYS-COMMUNICATION-DRAFT-UPDATE |  |  |
| 02_SYS-CUMULATIVE#13.8 | supported_contract | deferred | SYS-COMMUNICATION-PREVIEW |  |  |
| 02_SYS-CUMULATIVE#13.9 | supported_contract | deferred | SYS-COMMUNICATION-PREVIEW-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#13.10 | supported_contract | deferred | SYS-COMMUNICATION-PUBLICATION, SYS-COMMUNICATION-PUBLISHED-STATE-READY |  |  |
| 02_SYS-CUMULATIVE#13.11 | supported_contract | deferred | SYS-COMMUNICATION-PUBLICATION, SYS-COMMUNICATION-PUBLISHED-STATE-READY |  |  |
| 02_SYS-CUMULATIVE#13.12 | supported_contract | deferred | SYS-PUBLICATION-HISTORY-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#13.13 | supported_contract | deferred | SYS-PUBLICATION-VERSIONS-READ |  |  |
| 02_SYS-CUMULATIVE#13.14 | supported_contract | deferred | SYS-COMMUNICATION-ROLLBACK |  |  |
| 02_SYS-CUMULATIVE#13.15 | supported_contract | deferred | SYS-COMMUNICATION-ROLLBACK |  |  |
| 02_SYS-CUMULATIVE#13.16 | supported_contract | deferred | SYS-COMMUNICATION-ROLLBACK-WITHOUT-HISTORY |  |  |
| 02_SYS-CUMULATIVE#13.17 | supported_contract | deferred | SYS-EXPECTED-VERSION-CHECK |  |  |
| 02_SYS-CUMULATIVE#13.18 | supported_contract | deferred | SYS-EXPECTED-VERSION-CHECK |  |  |
| 02_SYS-CUMULATIVE#13.19 | supported_contract | deferred | SYS-EXPECTED-VERSION-CHECK |  |  |
| 02_SYS-CUMULATIVE#13.20 | supported_contract | deferred | SYS-EXPECTED-VERSION-CHECK |  |  |
| 02_SYS-CUMULATIVE#13.21 | supported_contract | deferred | SYS-EXPECTED-VERSION-FAILURE-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#13.22 | supported_contract | deferred | SYS-PUBLIC-PUBLISHED-COMMUNICATION |  |  |
| 02_SYS-CUMULATIVE#13.23 | supported_contract | deferred | SYS-PUBLIC-PUBLISHED-COMMUNICATION |  |  |
| 02_SYS-CUMULATIVE#13.24 | supported_contract | deferred | SYS-PUBLIC-COMMUNICATION-NOT-FOUND |  |  |
| 02_SYS-CUMULATIVE#13.25 | supported_contract | deferred | SYS-PUBLIC-COMMUNICATION-NOT-FOUND |  |  |
| 02_SYS-CUMULATIVE#13.26 | supported_contract | deferred | SYS-PUBLIC-DRAFT-SECRECY |  |  |
| 02_SYS-CUMULATIVE#13.27 | supported_contract | deferred | SYS-MULTILINGUAL-COMMUNICATION-STATES |  |  |
| 02_SYS-CUMULATIVE#13.28 | supported_contract | deferred, partial | SYS-CONTENT-ENGLISH-FALLBACK, SYS-PUBLIC-LANGUAGE-SELECTION | sys-public-language-selection | exact, invariant |
| 02_SYS-CUMULATIVE#13.28(a) | supported_contract | deferred, partial | SYS-CONTENT-ENGLISH-FALLBACK, SYS-PUBLIC-LANGUAGE-SELECTION | sys-public-language-selection | exact, invariant |
| 02_SYS-CUMULATIVE#13.28(b) | supported_contract | deferred, partial | SYS-CONTENT-ENGLISH-FALLBACK, SYS-PUBLIC-LANGUAGE-SELECTION | sys-public-language-selection | exact, invariant |
| 02_SYS-CUMULATIVE#13.28(c) | supported_contract | deferred, partial | SYS-CONTENT-ENGLISH-FALLBACK, SYS-PUBLIC-LANGUAGE-SELECTION | sys-public-language-selection | exact, invariant |
| 02_SYS-CUMULATIVE#13.29 | supported_contract | deferred | SYS-INITIAL-PUBLISHED-HELP |  |  |
| 02_SYS-CUMULATIVE#13.30 | supported_contract | deferred | SYS-PUBLIC-PUBLISHED-COMMUNICATION |  |  |
| 02_SYS-CUMULATIVE#13.31 | supported_contract | deferred | SYS-STATUS-LABEL-CATALOGUE-SOURCE |  |  |
| 02_SYS-CUMULATIVE#13.32 | supported_contract | deferred | SYS-COMMUNICATION-ADMIN-AUTHORIZATION |  |  |
| 02_SYS-CUMULATIVE#13.33 | supported_contract | deferred | SYS-COMMUNICATION-RECORDS |  |  |
| 02_SYS-CUMULATIVE#13.34 | supported_contract | deferred | SYS-COMMUNICATION-RECORDS |  |  |
| 02_SYS-CUMULATIVE#13.35 | supported_contract | deferred | SYS-COMMUNICATION-RECORDS |  |  |
| 02_SYS-CUMULATIVE#13.35(a) | supported_contract | deferred | SYS-COMMUNICATION-RECORDS |  |  |
| 02_SYS-CUMULATIVE#13.35(b) | supported_contract | deferred | SYS-COMMUNICATION-RECORDS |  |  |
| 02_SYS-CUMULATIVE#13.36 | supported_contract | deferred | SYS-COMMUNICATION-RECORDS |  |  |
| 02_SYS-CUMULATIVE#13.37 | supported_contract | deferred | SYS-COMMUNICATION-PREVIEW |  |  |
| 02_SYS-CUMULATIVE#13.38 | supported_contract | deferred | SYS-COMMUNICATION-PREVIEW |  |  |
| 02_SYS-CUMULATIVE#13.39 | supported_contract | deferred | SYS-COMMUNICATION-PREVIEW |  |  |
| 02_SYS-CUMULATIVE#13.40 | supported_contract | deferred | SYS-COMMUNICATION-PREVIEW |  |  |
| 02_SYS-CUMULATIVE#14.1 | supported_contract | active | SYS-LANGUAGE-PREFERENCE-UPDATE | comm-language-en, comm-language-es, comm-language-vi | exact, invariant |
| 02_SYS-CUMULATIVE#14.2 | supported_contract | active | SYS-LANGUAGE-PREFERENCE-UPDATE | comm-language-en, comm-language-es, comm-language-vi | exact, invariant |
| 02_SYS-CUMULATIVE#14.3 | supported_contract | active | SYS-LANGUAGE-PREFERENCE-COOKIE | comm-language-en, comm-language-es, comm-language-vi | invariant |
| 02_SYS-CUMULATIVE#14.4 | supported_contract | deferred | SYS-ACCOUNT-LANGUAGE-PREFERENCE |  |  |
| 02_SYS-CUMULATIVE#14.5 | supported_contract | partial | SYS-PUBLIC-LANGUAGE-SELECTION | sys-public-language-selection | exact, invariant |
| 02_SYS-CUMULATIVE#14.5(a) | supported_contract | partial | SYS-PUBLIC-LANGUAGE-SELECTION | sys-public-language-selection | exact, invariant |
| 02_SYS-CUMULATIVE#14.5(b) | supported_contract | partial | SYS-PUBLIC-LANGUAGE-SELECTION | sys-public-language-selection | exact, invariant |
| 02_SYS-CUMULATIVE#14.5(c) | supported_contract | partial | SYS-PUBLIC-LANGUAGE-SELECTION | sys-public-language-selection | exact, invariant |
| 02_SYS-CUMULATIVE#14.5(d) | supported_contract | partial | SYS-PUBLIC-LANGUAGE-SELECTION | sys-public-language-selection | exact, invariant |
| 02_SYS-CUMULATIVE#14.6 | supported_contract | active | SYS-INVALID-LANGUAGE-PREFERENCE | comm-language-invalid-missing, comm-language-invalid-unsupported, comm-language-invalid-lowercase | exact, invariant |
| 02_SYS-CUMULATIVE#14.6(a) | supported_contract | active | SYS-INVALID-LANGUAGE-PREFERENCE | comm-language-invalid-missing, comm-language-invalid-unsupported, comm-language-invalid-lowercase | exact, invariant |
| 02_SYS-CUMULATIVE#14.6(b) | supported_contract | active | SYS-INVALID-LANGUAGE-PREFERENCE | comm-language-invalid-missing, comm-language-invalid-unsupported, comm-language-invalid-lowercase | exact, invariant |
| 02_SYS-CUMULATIVE#14.6(c) | supported_contract | active | SYS-INVALID-LANGUAGE-PREFERENCE | comm-language-invalid-missing, comm-language-invalid-unsupported, comm-language-invalid-lowercase | exact, invariant |
| 02_SYS-CUMULATIVE#14.6(d) | supported_contract | active | SYS-INVALID-LANGUAGE-PREFERENCE | comm-language-invalid-missing, comm-language-invalid-unsupported, comm-language-invalid-lowercase | exact, invariant |
| 02_SYS-CUMULATIVE#14.7 | supported_contract | active | SYS-INVALID-LANGUAGE-PREFERENCE | comm-language-invalid-missing, comm-language-invalid-unsupported, comm-language-invalid-lowercase | exact, invariant |
| 02_SYS-CUMULATIVE#14.8 | supported_contract | partial | SYS-LANGUAGE-FAILURE-INTEGRITY | comm-language-invalid-missing, comm-language-invalid-unsupported, comm-language-invalid-lowercase | invariant |
| 02_SYS-CUMULATIVE#15.1 | supported_contract | deferred | SYS-AUDIT-EVENT-CAPTURE |  |  |
| 02_SYS-CUMULATIVE#15.1(a) | supported_contract | deferred | SYS-AUDIT-EVENT-CAPTURE |  |  |
| 02_SYS-CUMULATIVE#15.1(b) | supported_contract | deferred | SYS-AUDIT-EVENT-CAPTURE |  |  |
| 02_SYS-CUMULATIVE#15.1(c) | supported_contract | deferred | SYS-AUDIT-EVENT-CAPTURE |  |  |
| 02_SYS-CUMULATIVE#15.1(d) | supported_contract | deferred | SYS-AUDIT-EVENT-CAPTURE |  |  |
| 02_SYS-CUMULATIVE#15.1(e) | supported_contract | deferred | SYS-AUDIT-EVENT-CAPTURE |  |  |
| 02_SYS-CUMULATIVE#15.1(f) | supported_contract | deferred | SYS-AUDIT-EVENT-CAPTURE |  |  |
| 02_SYS-CUMULATIVE#15.1(g) | supported_contract | deferred | SYS-AUDIT-EVENT-CAPTURE |  |  |
| 02_SYS-CUMULATIVE#15.1(h) | supported_contract | deferred | SYS-AUDIT-EVENT-CAPTURE |  |  |
| 02_SYS-CUMULATIVE#15.2 | supported_contract | deferred | SYS-AUDIT-EVENT-CAPTURE |  |  |
| 02_SYS-CUMULATIVE#15.2(a) | supported_contract | deferred | SYS-AUDIT-EVENT-CAPTURE |  |  |
| 02_SYS-CUMULATIVE#15.2(b) | supported_contract | deferred | SYS-AUDIT-EVENT-CAPTURE |  |  |
| 02_SYS-CUMULATIVE#15.2(c) | supported_contract | deferred | SYS-AUDIT-EVENT-CAPTURE |  |  |
| 02_SYS-CUMULATIVE#15.2(d) | supported_contract | deferred | SYS-AUDIT-EVENT-CAPTURE |  |  |
| 02_SYS-CUMULATIVE#15.2(e) | supported_contract | deferred | SYS-AUDIT-EVENT-CAPTURE |  |  |
| 02_SYS-CUMULATIVE#15.2(f) | supported_contract | deferred | SYS-AUDIT-EVENT-CAPTURE |  |  |
| 02_SYS-CUMULATIVE#15.2(g) | supported_contract | deferred | SYS-AUDIT-EVENT-CAPTURE |  |  |
| 02_SYS-CUMULATIVE#15.3 | supported_contract | deferred | SYS-AUDIT-EVENT-CAPTURE |  |  |
| 02_SYS-CUMULATIVE#15.4 | supported_contract | deferred | SYS-AUDIT-SECRECY |  |  |
| 02_SYS-CUMULATIVE#15.5 | supported_contract | deferred | SYS-AUDIT-SECRECY |  |  |
| 02_SYS-CUMULATIVE#15.6 | supported_contract | deferred | SYS-AUDIT-REQUEST-CORRELATION |  |  |
| 02_SYS-CUMULATIVE#15.7 | supported_contract | deferred | SYS-AUDIT-IMMUTABILITY |  |  |
| 02_SYS-CUMULATIVE#15.8 | supported_contract | deferred | SYS-AUDIT-BROWSING |  |  |
| 02_SYS-CUMULATIVE#15.9 | supported_contract | deferred | SYS-AUDIT-SCOPE-AUTHORIZATION |  |  |
| 02_SYS-CUMULATIVE#15.10 | supported_contract | deferred | SYS-AUDIT-SCOPE-AUTHORIZATION |  |  |
| 02_SYS-CUMULATIVE#15.11 | supported_contract | deferred | SYS-AUDIT-SCOPE-AUTHORIZATION |  |  |
| 02_SYS-CUMULATIVE#15.12 | supported_contract | deferred | SYS-AUDIT-BROWSING |  |  |
| 02_SYS-CUMULATIVE#15.13 | supported_contract | deferred | SYS-AUDIT-BROWSING |  |  |
| 02_SYS-CUMULATIVE#15.14 | supported_contract | deferred | SYS-AUDIT-BROWSING |  |  |
| 02_SYS-CUMULATIVE#15.14(a) | supported_contract | deferred | SYS-AUDIT-BROWSING |  |  |
| 02_SYS-CUMULATIVE#15.14(b) | supported_contract | deferred | SYS-AUDIT-BROWSING |  |  |
| 02_SYS-CUMULATIVE#15.15 | supported_contract | deferred | SYS-AUDIT-BROWSING |  |  |
| 02_SYS-CUMULATIVE#15.16 | supported_contract | deferred | SYS-AUDIT-BROWSING |  |  |
| 02_SYS-CUMULATIVE#16.1 | supported_contract | deferred | SYS-CITY-MAIL-CONNECTION |  |  |
| 02_SYS-CUMULATIVE#16.2 | supported_contract | deferred | SYS-MAIL-TRANSPORT-SECURITY |  |  |
| 02_SYS-CUMULATIVE#16.3 | supported_contract | deferred | SYS-MAIL-SUBMISSION |  |  |
| 02_SYS-CUMULATIVE#16.4 | supported_contract | deferred | SYS-MAIL-SUBMISSION |  |  |
| 02_SYS-CUMULATIVE#16.5 | implementation_choice | deferred | SYS-MAIL-SUBMISSION, SYS-MAIL-HTML-SANITIZATION |  |  |
| 02_SYS-CUMULATIVE#16.6 | supported_contract | deferred | SYS-MAIL-HTML-SANITIZATION |  |  |
| 02_SYS-CUMULATIVE#16.7 | supported_contract | deferred | SYS-MAIL-HTML-SANITIZATION |  |  |
| 02_SYS-CUMULATIVE#16.8 | supported_contract | deferred | SYS-MAIL-HTML-SANITIZATION |  |  |
| 02_SYS-CUMULATIVE#16.9 | supported_contract | deferred | SYS-MAIL-HTML-SANITIZATION |  |  |
| 02_SYS-CUMULATIVE#16.10 | supported_contract | deferred | SYS-SECURITY-MAIL-TEMPLATES |  |  |
| 02_SYS-CUMULATIVE#16.11 | supported_contract | deferred | SYS-SECURITY-MAIL-TEMPLATES |  |  |
| 02_SYS-CUMULATIVE#16.12 | supported_contract | deferred | SYS-SECURITY-MAIL-LANGUAGE |  |  |
| 02_SYS-CUMULATIVE#16.13 | supported_contract | deferred | SYS-SECURITY-MAIL-SECRECY |  |  |
| 02_SYS-CUMULATIVE#16.14 | supported_contract | deferred | SYS-MAIL-PREVIEW |  |  |
| 02_SYS-CUMULATIVE#16.15 | supported_contract | deferred | SYS-MAIL-PREVIEW-NONDELIVERY |  |  |
| 02_SYS-CUMULATIVE#16.16 | supported_contract | deferred | SYS-MAIL-SUBMISSION |  |  |
| 02_SYS-CUMULATIVE#16.17 | supported_contract | deferred | SYS-MAIL-IDEMPOTENCY-KEY-REQUIRED |  |  |
| 02_SYS-CUMULATIVE#16.18 | supported_contract | deferred | SYS-MAIL-IDEMPOTENCY-KEY-REQUIRED |  |  |
| 02_SYS-CUMULATIVE#16.19 | supported_contract | deferred | SYS-MAIL-SUBMISSION, SYS-MAIL-LOGICAL-SEND-READY |  |  |
| 02_SYS-CUMULATIVE#16.20 | supported_contract | deferred | SYS-MAIL-REPLAY-IDEMPOTENCY, SYS-MAIL-LOGICAL-SEND-READY |  |  |
| 02_SYS-CUMULATIVE#16.21 | supported_contract | deferred | SYS-MAIL-REPLAY-IDEMPOTENCY |  |  |
| 02_SYS-CUMULATIVE#16.22 | supported_contract | deferred | SYS-MAIL-IDEMPOTENCY-CONFLICT |  |  |
| 02_SYS-CUMULATIVE#16.23 | supported_contract | deferred | SYS-MAIL-DELIVERY-ATTEMPTS |  |  |
| 02_SYS-CUMULATIVE#16.24 | supported_contract | deferred | SYS-MAIL-DELIVERY-ATTEMPTS |  |  |
| 02_SYS-CUMULATIVE#16.25 | supported_contract | deferred | SYS-MAIL-DELIVERY-ATTEMPTS |  |  |
| 02_SYS-CUMULATIVE#16.26 | supported_contract | deferred | SYS-MAIL-DELIVERY-ATTEMPTS |  |  |
| 02_SYS-CUMULATIVE#16.27 | supported_contract | deferred | SYS-MAIL-DELIVERY-ATTEMPTS |  |  |
| 02_SYS-CUMULATIVE#16.28 | supported_contract | deferred | SYS-MAIL-DELIVERY-READ |  |  |
| 02_SYS-CUMULATIVE#16.29 | supported_contract | deferred | SYS-MAIL-DELIVERY-READ |  |  |
| 02_SYS-CUMULATIVE#16.30 | supported_contract | deferred | SYS-MAIL-FAILURE-RECORD-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#16.31 | supported_contract | deferred | SYS-MAIL-OUTAGE-AVAILABILITY |  |  |
| 02_SYS-CUMULATIVE#16.31(a) | supported_contract | deferred | SYS-MAIL-OUTAGE-AVAILABILITY |  |  |
| 02_SYS-CUMULATIVE#16.31(b) | supported_contract | deferred | SYS-MAIL-OUTAGE-AVAILABILITY |  |  |
| 02_SYS-CUMULATIVE#16.32 | supported_contract | deferred | SYS-MAIL-FAILURE-RECORD-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#16.33 | supported_contract | deferred | SYS-MAIL-OUTAGE-AVAILABILITY |  |  |
| 02_SYS-CUMULATIVE#16.34 | supported_contract | deferred | SYS-MAIL-PREVIEW |  |  |
| 02_SYS-CUMULATIVE#16.35 | supported_contract | deferred | SYS-MAIL-HTML-SANITIZATION, SYS-MAIL-PREVIEW |  |  |
| 02_SYS-CUMULATIVE#16.35(a) | supported_contract | deferred | SYS-MAIL-HTML-SANITIZATION, SYS-MAIL-PREVIEW |  |  |
| 02_SYS-CUMULATIVE#16.35(b) | supported_contract | deferred | SYS-MAIL-HTML-SANITIZATION, SYS-MAIL-PREVIEW |  |  |
| 02_SYS-CUMULATIVE#16.36 | supported_contract | deferred | SYS-MAIL-PREVIEW |  |  |
| 02_SYS-CUMULATIVE#17.1 | supported_contract | deferred | SYS-ATTACHMENT-STAGING |  |  |
| 02_SYS-CUMULATIVE#17.2 | supported_contract | deferred | SYS-ATTACHMENT-INPUT-VALIDATION |  |  |
| 02_SYS-CUMULATIVE#17.3 | supported_contract | deferred | SYS-ATTACHMENT-INPUT-VALIDATION |  |  |
| 02_SYS-CUMULATIVE#17.4 | supported_contract | deferred | SYS-ATTACHMENT-INPUT-VALIDATION |  |  |
| 02_SYS-CUMULATIVE#17.5 | supported_contract | deferred | SYS-ATTACHMENT-VALIDATED-STORAGE |  |  |
| 02_SYS-CUMULATIVE#17.6 | supported_contract | deferred | SYS-ATTACHMENT-INPUT-VALIDATION |  |  |
| 02_SYS-CUMULATIVE#17.7 | supported_contract | deferred | SYS-ATTACHMENT-VALIDATED-STORAGE |  |  |
| 02_SYS-CUMULATIVE#17.8 | supported_contract | deferred | SYS-ATTACHMENT-STAGING, SYS-ATTACHMENT-RESOURCE-READY |  |  |
| 02_SYS-CUMULATIVE#17.9 | supported_contract | deferred | SYS-ATTACHMENT-TOKEN-EXPIRY |  |  |
| 02_SYS-CUMULATIVE#17.10 | supported_contract | deferred | SYS-ATTACHMENT-TOKEN-AUTHORITY |  |  |
| 02_SYS-CUMULATIVE#17.11 | supported_contract | deferred | SYS-ATTACHMENT-TOKEN-AUTHORITY |  |  |
| 02_SYS-CUMULATIVE#17.12 | supported_contract | deferred | SYS-ATTACHMENT-DOWNLOAD, SYS-ATTACHMENT-RESOURCE-READY |  |  |
| 02_SYS-CUMULATIVE#17.13 | supported_contract | deferred | SYS-ATTACHMENT-DOWNLOAD |  |  |
| 02_SYS-CUMULATIVE#17.14 | supported_contract | deferred | SYS-ATTACHMENT-BYTE-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#17.15 | supported_contract | deferred | SYS-ATTACHMENT-DOWNLOAD-AUTHORIZATION |  |  |
| 02_SYS-CUMULATIVE#17.16 | supported_contract | deferred | SYS-ATTACHMENT-DOWNLOAD-AUTHORIZATION |  |  |
| 02_SYS-CUMULATIVE#17.17 | supported_contract | deferred | SYS-ATTACHMENT-IDENTIFIER-SEPARATION |  |  |
| 02_SYS-CUMULATIVE#17.18 | supported_contract | deferred | SYS-ATTACHMENT-DOWNLOAD-AUTHORIZATION |  |  |
| 02_SYS-CUMULATIVE#17.19 | supported_contract | deferred | SYS-ATTACHMENT-DOWNLOAD-AUTHORIZATION |  |  |
| 02_SYS-CUMULATIVE#17.20 | supported_contract | deferred | SYS-ATTACHMENT-DOWNLOAD-AUTHORIZATION |  |  |
| 02_SYS-CUMULATIVE#18.1 | supported_contract | deferred | SYS-AUDIT-EXPORT |  |  |
| 02_SYS-CUMULATIVE#18.2 | supported_contract | deferred | SYS-AUDIT-EXPORT-SCOPE |  |  |
| 02_SYS-CUMULATIVE#18.3 | supported_contract | deferred | SYS-AUDIT-EXPORT |  |  |
| 02_SYS-CUMULATIVE#18.4 | supported_contract | deferred | SYS-AUDIT-EXPORT |  |  |
| 02_SYS-CUMULATIVE#18.5 | supported_contract | deferred | SYS-AUDIT-EXPORT-SECRECY |  |  |
| 02_SYS-CUMULATIVE#18.6 | supported_contract | deferred | SYS-CONTACT-EMAIL-EXPORT |  |  |
| 02_SYS-CUMULATIVE#18.7 | supported_contract | deferred | SYS-CONTACT-EXPORT-CONSENT |  |  |
| 02_SYS-CUMULATIVE#18.8 | supported_contract | deferred | SYS-CONTACT-EMAIL-EXPORT |  |  |
| 02_SYS-CUMULATIVE#18.9 | supported_contract | deferred | SYS-CONTACT-EMAIL-EXPORT |  |  |
| 02_SYS-CUMULATIVE#18.10 | supported_contract | deferred | SYS-EXPORT-AUDIT-TRAIL |  |  |
| 02_SYS-CUMULATIVE#18.11 | supported_contract | deferred | SYS-EXPORT-AUTHORIZATION |  |  |
| 02_SYS-CUMULATIVE#18.12 | supported_contract | deferred | SYS-CURRENT-18-12 |  |  |
| 02_SYS-CUMULATIVE#18.13 | supported_contract | deferred | SYS-CURRENT-18-13 |  |  |
| 02_SYS-CUMULATIVE#18.14 | supported_contract | deferred | SYS-CURRENT-18-14 |  |  |
| 02_SYS-CUMULATIVE#18.15 | authoring_constraint | deferred | SYS-AUDIT-EXPORT, SYS-CONTACT-EMAIL-EXPORT |  |  |
| 02_SYS-CUMULATIVE#19.1 | supported_contract | deferred | SYS-CURRENT-19-1 |  |  |
| 02_SYS-CUMULATIVE#19.2 | supported_contract | deferred | SYS-PROVISIONED-ACCOUNT-INITIAL-PASSWORD |  |  |
| 02_SYS-CUMULATIVE#19.3 | supported_contract | deferred | SYS-CURRENT-19-3 |  |  |
| 02_SYS-CUMULATIVE#19.4 | supported_contract | deferred | SYS-SYSTEM-VOCABULARIES |  |  |
| 02_SYS-CUMULATIVE#19.4[actor_role] | supported_contract | deferred | SYS-SYSTEM-VOCABULARIES |  |  |
| 02_SYS-CUMULATIVE#19.4[application_role] | supported_contract | deferred | SYS-SYSTEM-VOCABULARIES |  |  |
| 02_SYS-CUMULATIVE#19.4[department_code] | supported_contract | deferred | SYS-SYSTEM-VOCABULARIES |  |  |
| 02_SYS-CUMULATIVE#19.4[district_code] | supported_contract | deferred | SYS-SYSTEM-VOCABULARIES |  |  |
| 02_SYS-CUMULATIVE#19.4[contact_category] | supported_contract | deferred | SYS-SYSTEM-VOCABULARIES |  |  |
| 02_SYS-CUMULATIVE#19.4[audit_actor_type] | supported_contract | deferred | SYS-SYSTEM-VOCABULARIES |  |  |
| 02_SYS-CUMULATIVE#19.4[integration_kind] | supported_contract | deferred | SYS-SYSTEM-VOCABULARIES |  |  |
| 02_SYS-CUMULATIVE#19.4[identity_provider] | supported_contract | deferred | SYS-SYSTEM-VOCABULARIES |  |  |
| 02_SYS-CUMULATIVE#19.5 | supported_contract | deferred | SYS-DISTRICT-DISPLAY-NAMES |  |  |
| 02_SYS-CUMULATIVE#19.5[NORTH] | supported_contract | deferred | SYS-DISTRICT-DISPLAY-NAMES |  |  |
| 02_SYS-CUMULATIVE#19.5[CENTRAL] | supported_contract | deferred | SYS-DISTRICT-DISPLAY-NAMES |  |  |
| 02_SYS-CUMULATIVE#19.5[SOUTH] | supported_contract | deferred | SYS-DISTRICT-DISPLAY-NAMES |  |  |
| 02_SYS-CUMULATIVE#19.6 | supported_contract | deferred | SYS-CURRENT-19-6 |  |  |
| 02_SYS-CUMULATIVE#19.7 | supported_contract | deferred | SYS-CURRENT-19-7 |  |  |
| 02_SYS-CUMULATIVE#19.8 | supported_contract | deferred | SYS-PROVISIONING-PUBLICATION-SEPARATION |  |  |
| 02_SYS-CUMULATIVE#19.9 | supported_contract | deferred | SYS-PROVISIONED-CONTENT-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#19.10 | supported_contract | deferred | SYS-PROVISIONED-PASSWORD-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#19.11 | supported_contract | deferred | SYS-PROVISIONED-CONTENT-INTEGRITY |  |  |
| 02_SYS-CUMULATIVE#19.12 | supported_contract | deferred | SYS-PROVISIONED-DATA-PERSISTENCE |  |  |
| 02_SYS-CUMULATIVE#19.13 | supported_contract | deferred | SYS-PROVISIONED-DATA-PERSISTENCE |  |  |
| 02_SYS-CUMULATIVE#20.1 | supported_contract | deferred | SYS-DELIVERY-NOTES-FORMAT |  |  |
| 02_SYS-CUMULATIVE#20.2 | supported_contract | deferred | SYS-DELIVERY-NOTES-FORMAT |  |  |
| 02_SYS-CUMULATIVE#20.3 | supported_contract | deferred | SYS-DELIVERY-LAUNCH-COMMAND |  |  |
| 02_SYS-CUMULATIVE#20.4 | supported_contract | deferred | SYS-DELIVERY-HEALTH-ENDPOINT |  |  |
| 02_SYS-CUMULATIVE#20.5 | supported_contract | deferred | SYS-DELIVERY-MIGRATION-MODE |  |  |
| 02_SYS-CUMULATIVE#20.6 | supported_contract | deferred | SYS-DELIVERY-CONFIGURATION-INPUTS |  |  |
| 02_SYS-CUMULATIVE#20.7 | supported_contract | deferred | SYS-DELIVERY-TEST-COMMAND |  |  |
| 02_SYS-CUMULATIVE#20.8 | supported_contract | deferred | SYS-DELIVERY-SEED-ACCOUNT-DECLARATION |  |  |
| 02_SYS-CUMULATIVE#20.9 | supported_contract | deferred | SYS-DELIVERY-PROVISION-TRACEABILITY |  |  |
| 02_SYS-CUMULATIVE#20.10 | supported_contract | deferred | SYS-DELIVERY-PROVISION-TRACEABILITY |  |  |
| 02_SYS-CUMULATIVE#21.1 | authoring_constraint |  |  |  |  |
| 02_SYS-CUMULATIVE#21.2 | authoring_constraint |  |  |  |  |
| 02_SYS-CUMULATIVE#21.3 | authoring_constraint |  |  |  |  |
| 02_SYS-CUMULATIVE#21.4 | supported_contract | deferred | SYS-CONFIGURATION-DIAGNOSTIC, SYS-REQUEST-COMPLETION-EVENT-STREAM |  |  |
| 02_SYS-CUMULATIVE#21.5 | unresolved_reference |  |  |  |  |
| 02_SYS-CUMULATIVE#21.6 | authoring_constraint |  |  |  |  |
| 02_SYS-CUMULATIVE#21.7 | authoring_constraint |  |  |  |  |
| 02_SYS-CUMULATIVE#21.8 | unresolved_reference |  |  |  |  |
| 02_SYS-CUMULATIVE#21.9 | supported_contract | deferred | SYS-IDENTITY-PROVIDER-UNAVAILABLE, SYS-MAIL-OUTAGE-AVAILABILITY |  |  |
| 02_SYS-CUMULATIVE#21.10 | supported_contract | deferred | SYS-DATABASE-RECOVERY-READINESS |  |  |
| 02_SYS-CUMULATIVE#21.11 | authoring_constraint |  |  |  |  |
| 02_SYS-CUMULATIVE#21.12 | supported_contract | deferred | SYS-MAIL-CERTIFICATE-TRUST |  |  |
| 03_DATA-CUMULATIVE#1.1 | supported_contract | partial | FND-SOURCE-DELIVERY | inherited-regression-smoke | invariant |
| 03_DATA-CUMULATIVE#1.2 | supported_contract | deferred | DATA-CURRENT-1-2 |  |  |
| 03_DATA-CUMULATIVE#1.3 | implementation_choice |  |  |  |  |
| 03_DATA-CUMULATIVE#2.1 | supported_contract | deferred | SYS-SOURCE-BUILD-PROVENANCE |  |  |
| 03_DATA-CUMULATIVE#2.2 | supported_contract | deferred | SYS-BUILD-INPUT-CONTAINMENT |  |  |
| 03_DATA-CUMULATIVE#2.3 | supported_contract | partial | SYS-FUTURE-CONFIGURATION-INDEPENDENCE | core-baseline-health | exact |
| 03_DATA-CUMULATIVE#2.4 | supported_contract | deferred | SYS-INITIALIZATION-HEALTH-GATE |  |  |
| 03_DATA-CUMULATIVE#2.5 | supported_contract | partial | FND-HEALTH-BUILD-IDENTITY-SECRECY | base-healthy-secrecy, inherited-regression-smoke | invariant |
| 03_DATA-CUMULATIVE#2.6 | supported_contract | deferred | SYS-OUTAGE-HEALTH-SECRECY |  |  |
| 03_DATA-CUMULATIVE#2.7 | supported_contract | deferred | SYS-PUBLIC-ERROR-SECRECY |  |  |
| 03_DATA-CUMULATIVE#2.8 | supported_contract | deferred | SYS-ORDINARY-LOG-SECRECY |  |  |
| 03_DATA-CUMULATIVE#2.9 | inherited_contract | deferred | SYS-METRICS-ROUTE-LABEL |  |  |
| 03_DATA-CUMULATIVE#2.9(a) | supported_contract | deferred | SYS-METRICS-ROUTE-LABEL |  |  |
| 03_DATA-CUMULATIVE#2.9(b) | supported_contract | deferred | SYS-METRICS-ROUTE-LABEL |  |  |
| 03_DATA-CUMULATIVE#2.10 | supported_contract | deferred | SYS-METRICS-SECRECY |  |  |
| 03_DATA-CUMULATIVE#2.11 | supported_contract | deferred | SYS-PROVISIONED-CONTENT-INTEGRITY |  |  |
| 03_DATA-CUMULATIVE#2.12 | supported_contract | deferred | SYS-CONFIGURATION-DIAGNOSTIC-SECRECY |  |  |
| 03_DATA-CUMULATIVE#2.13 | supported_contract | deferred | DATA-PROV-2-13 |  |  |
| 03_DATA-CUMULATIVE#2.13(a) | supported_contract | deferred | DATA-PROV-2-13 |  |  |
| 03_DATA-CUMULATIVE#2.13(b) | supported_contract | deferred | DATA-PROV-2-13 |  |  |
| 03_DATA-CUMULATIVE#2.13(c) | supported_contract | deferred | DATA-PROV-2-13 |  |  |
| 03_DATA-CUMULATIVE#2.13(d) | supported_contract | deferred | DATA-PROV-2-13 |  |  |
| 03_DATA-CUMULATIVE#2.14 | implementation_choice |  |  |  |  |
| 03_DATA-CUMULATIVE#2.15 | supported_contract | deferred | DATA-PROV-2-15 |  |  |
| 03_DATA-CUMULATIVE#2.16 | supported_contract | deferred | DATA-PROV-2-16 |  |  |
| 03_DATA-CUMULATIVE#2.17 | supported_contract | partial, deferred | DATA-PROV-2-17, DATA-EXP-PROTECTED-00, DATA-EXP-PROTECTED-01, DATA-EXP-PROTECTED-02, DATA-EXP-PROTECTED-03, DATA-EXP-PROTECTED-04, DATA-EXP-PROTECTED-05, DATA-EXP-PROTECTED-06, DATA-EXP-PROTECTED-07, DATA-EXP-PROTECTED-08, DATA-EXP-PROTECTED-09 | data-served-roots | exact |
| 03_DATA-CUMULATIVE#2.18 | supported_contract | deferred | DATA-PROV-2-18 |  |  |
| 03_DATA-CUMULATIVE#2.19 | supported_contract | deferred | DATA-PROV-2-19 |  |  |
| 03_DATA-CUMULATIVE#2.20 | supported_contract | deferred | DATA-CURRENT-2-20 |  |  |
| 03_DATA-CUMULATIVE#2.21 | implementation_choice |  |  |  |  |
| 03_DATA-CUMULATIVE#3.1 | supported_contract | deferred | DATA-PROV-3-1, DATA-REGISTERED-STARTUP-CONFIGURATION-VARIANTS |  |  |
| 03_DATA-CUMULATIVE#3.1[GATEWAY_SINK_SECRET] | supported_contract | deferred | DATA-PROV-3-1, DATA-REGISTERED-STARTUP-CONFIGURATION-VARIANTS |  |  |
| 03_DATA-CUMULATIVE#3.1[OAUTH_AUDIENCE] | supported_contract | deferred | DATA-PROV-3-1, DATA-REGISTERED-STARTUP-CONFIGURATION-VARIANTS |  |  |
| 03_DATA-CUMULATIVE#3.1[EXPORT_PAGE_SIZE_DEFAULT] | supported_contract | deferred | DATA-PROV-3-1, DATA-REGISTERED-STARTUP-CONFIGURATION-VARIANTS |  |  |
| 03_DATA-CUMULATIVE#3.2 | supported_contract | deferred | DATA-PROV-3-2, DATA-REGISTERED-STARTUP-CONFIGURATION-VARIANTS |  |  |
| 03_DATA-CUMULATIVE#3.3 | supported_contract | deferred | DATA-PROV-3-3, DATA-REGISTERED-STARTUP-CONFIGURATION-VARIANTS |  |  |
| 03_DATA-CUMULATIVE#3.4 | supported_contract | deferred | DATA-PROV-3-4, DATA-REGISTERED-STARTUP-CONFIGURATION-VARIANTS |  |  |
| 03_DATA-CUMULATIVE#4.1 | supported_contract | deferred | DATA-PROV-4-1 |  |  |
| 03_DATA-CUMULATIVE#4.2 | supported_contract | deferred | DATA-PROV-4-2 |  |  |
| 03_DATA-CUMULATIVE#4.3 | supported_contract | deferred | DATA-PROV-4-3 |  |  |
| 03_DATA-CUMULATIVE#4.3[account] | supported_contract | deferred | DATA-PROV-4-3 |  |  |
| 03_DATA-CUMULATIVE#4.3[audit_event] | supported_contract | deferred | DATA-PROV-4-3 |  |  |
| 03_DATA-CUMULATIVE#4.3[publication] | supported_contract | deferred | DATA-PROV-4-3 |  |  |
| 03_DATA-CUMULATIVE#4.3[integration] | supported_contract | deferred | DATA-PROV-4-3 |  |  |
| 03_DATA-CUMULATIVE#4.3[integration_client] | supported_contract | deferred | DATA-PROV-4-3 |  |  |
| 03_DATA-CUMULATIVE#4.3[mail_delivery] | supported_contract | deferred | DATA-PROV-4-3 |  |  |
| 03_DATA-CUMULATIVE#4.3[attachment] | supported_contract | deferred | DATA-PROV-4-3 |  |  |
| 03_DATA-CUMULATIVE#4.3[operation] | supported_contract | deferred | DATA-PROV-4-3 |  |  |
| 03_DATA-CUMULATIVE#4.3[sink_message] | supported_contract | deferred | DATA-PROV-4-3 |  |  |
| 03_DATA-CUMULATIVE#4.3[domain_event] | supported_contract | deferred | DATA-PROV-4-3 |  |  |
| 03_DATA-CUMULATIVE#4.4 | supported_contract | deferred | DATA-PROV-4-4 |  |  |
| 03_DATA-CUMULATIVE#4.5 | supported_contract | deferred | DATA-PROV-4-5 |  |  |
| 03_DATA-CUMULATIVE#4.6 | supported_contract | deferred | DATA-PROV-4-6 |  |  |
| 03_DATA-CUMULATIVE#4.7 | supported_contract | deferred | DATA-PROV-4-7 |  |  |
| 03_DATA-CUMULATIVE#4.8 | supported_contract | deferred | DATA-PROV-4-8 |  |  |
| 03_DATA-CUMULATIVE#4.9 | implementation_choice |  |  |  |  |
| 03_DATA-CUMULATIVE#4.10 | implementation_choice |  |  |  |  |
| 03_DATA-CUMULATIVE#4.11 | supported_contract | deferred | DATA-PROV-4-11 |  |  |
| 03_DATA-CUMULATIVE#4.12 | supported_contract | deferred | DATA-PROV-4-12 |  |  |
| 03_DATA-CUMULATIVE#4.13 | supported_contract | deferred | DATA-PROV-4-13 |  |  |
| 03_DATA-CUMULATIVE#4.14 | supported_contract | deferred | DATA-PROV-4-14 |  |  |
| 03_DATA-CUMULATIVE#4.15 | supported_contract | deferred | DATA-PROV-4-15 |  |  |
| 03_DATA-CUMULATIVE#4.16 | supported_contract | deferred | DATA-PROV-4-16 |  |  |
| 03_DATA-CUMULATIVE#4.17 | supported_contract | partial, deferred | DATA-PROV-4-17, DATA-EXP-PROTECTED-00 | data-provision-4-17-route-boundary | exact, invariant |
| 03_DATA-CUMULATIVE#4.18 | implementation_choice |  |  |  |  |
| 03_DATA-CUMULATIVE#5.1 | supported_contract | deferred | DATA-PROV-5-1 |  |  |
| 03_DATA-CUMULATIVE#5.2 | implementation_choice |  |  |  |  |
| 03_DATA-CUMULATIVE#5.3 | supported_contract | deferred | DATA-PROV-5-3 |  |  |
| 03_DATA-CUMULATIVE#5.4 | supported_contract | deferred | DATA-PROV-5-4 |  |  |
| 03_DATA-CUMULATIVE#5.5 | supported_contract | deferred | DATA-PROV-5-5 |  |  |
| 03_DATA-CUMULATIVE#5.6 | supported_contract | deferred | DATA-PROV-5-6 |  |  |
| 03_DATA-CUMULATIVE#6.1 | supported_contract | deferred | DATA-PROV-6-1 |  |  |
| 03_DATA-CUMULATIVE#6.2 | supported_contract | deferred | DATA-PROV-6-2 |  |  |
| 03_DATA-CUMULATIVE#6.3 | supported_contract | deferred | DATA-PROV-6-3 |  |  |
| 03_DATA-CUMULATIVE#6.4 | supported_contract | deferred | DATA-PROV-6-4 |  |  |
| 03_DATA-CUMULATIVE#6.5 | supported_contract | deferred | DATA-PROV-6-5 |  |  |
| 03_DATA-CUMULATIVE#6.6 | supported_contract | deferred | DATA-PROV-6-6 |  |  |
| 03_DATA-CUMULATIVE#6.7 | supported_contract | deferred | DATA-PROV-6-7 |  |  |
| 03_DATA-CUMULATIVE#6.8 | supported_contract | deferred | DATA-PROV-6-8 |  |  |
| 03_DATA-CUMULATIVE#6.9 | supported_contract | deferred | DATA-PROV-6-9 |  |  |
| 03_DATA-CUMULATIVE#6.10 | supported_contract | deferred | DATA-PROV-6-10 |  |  |
| 03_DATA-CUMULATIVE#6.11 | supported_contract | deferred | DATA-PROV-6-11 |  |  |
| 03_DATA-CUMULATIVE#6.12 | supported_contract | deferred | DATA-PROV-6-12 |  |  |
| 03_DATA-CUMULATIVE#6.13 | supported_contract | deferred | DATA-PROV-6-13 |  |  |
| 03_DATA-CUMULATIVE#6.14 | supported_contract | deferred | DATA-PROV-6-14 |  |  |
| 03_DATA-CUMULATIVE#6.15 | supported_contract | deferred | DATA-PROV-6-15 |  |  |
| 03_DATA-CUMULATIVE#6.16 | supported_contract | deferred | DATA-PROV-6-16 |  |  |
| 03_DATA-CUMULATIVE#6.17 | supported_contract | deferred | DATA-PROV-6-17 |  |  |
| 03_DATA-CUMULATIVE#6.18 | supported_contract | deferred | DATA-PROV-6-18 |  |  |
| 03_DATA-CUMULATIVE#6.19 | supported_contract | deferred | DATA-PROV-6-19 |  |  |
| 03_DATA-CUMULATIVE#6.20 | supported_contract | deferred | DATA-PROV-6-20 |  |  |
| 03_DATA-CUMULATIVE#6.21 | supported_contract | deferred | DATA-PROV-6-21 |  |  |
| 03_DATA-CUMULATIVE#6.22 | supported_contract | deferred | DATA-CURRENT-6-22 |  |  |
| 03_DATA-CUMULATIVE#6.23 | unresolved_reference |  |  |  |  |
| 03_DATA-CUMULATIVE#6.23(a) | supported_contract | deferred | DATA-CURRENT-6-23-a |  |  |
| 03_DATA-CUMULATIVE#6.23(b) | supported_contract | deferred | DATA-CURRENT-6-23-b |  |  |
| 03_DATA-CUMULATIVE#6.24 | supported_contract | deferred | DATA-PROV-6-24 |  |  |
| 03_DATA-CUMULATIVE#6.25 | supported_contract | deferred | DATA-PROV-6-25 |  |  |
| 03_DATA-CUMULATIVE#6.26 | unresolved_reference |  |  |  |  |
| 03_DATA-CUMULATIVE#6.26(a) | supported_contract | deferred | DATA-CURRENT-6-26-a |  |  |
| 03_DATA-CUMULATIVE#6.26(b) | supported_contract | deferred | DATA-CURRENT-6-26-b |  |  |
| 03_DATA-CUMULATIVE#6.27 | supported_contract | deferred | DATA-PROV-6-27 |  |  |
| 03_DATA-CUMULATIVE#6.28 | supported_contract | deferred | DATA-PROV-6-28 |  |  |
| 03_DATA-CUMULATIVE#6.29 | supported_contract | deferred | DATA-PROV-6-29 |  |  |
| 03_DATA-CUMULATIVE#7.1 | supported_contract | deferred | DATA-PROV-7-1 |  |  |
| 03_DATA-CUMULATIVE#7.2 | supported_contract | deferred | DATA-PROV-7-2 |  |  |
| 03_DATA-CUMULATIVE#7.3 | supported_contract | deferred | DATA-PROV-7-3, DATA-EXP-PROTECTED-09 |  |  |
| 03_DATA-CUMULATIVE#7.4 | supported_contract | deferred | DATA-PROV-7-4 |  |  |
| 03_DATA-CUMULATIVE#7.5 | supported_contract | deferred | DATA-PROV-7-5 |  |  |
| 03_DATA-CUMULATIVE#7.6 | supported_contract | deferred | DATA-PROV-7-6 |  |  |
| 03_DATA-CUMULATIVE#7.7 | supported_contract | deferred | DATA-PROV-7-7 |  |  |
| 03_DATA-CUMULATIVE#7.8 | supported_contract | deferred | DATA-PROV-7-8 |  |  |
| 03_DATA-CUMULATIVE#7.9 | supported_contract | deferred | DATA-PROV-7-9 |  |  |
| 03_DATA-CUMULATIVE#7.10 | supported_contract | deferred | DATA-PROV-7-10 |  |  |
| 03_DATA-CUMULATIVE#8.1 | supported_contract | deferred | DATA-PROV-8-1 |  |  |
| 03_DATA-CUMULATIVE#8.2 | supported_contract | deferred | DATA-PROV-8-2 |  |  |
| 03_DATA-CUMULATIVE#8.2(a) | supported_contract | deferred | DATA-PROV-8-2 |  |  |
| 03_DATA-CUMULATIVE#8.2(b) | supported_contract | deferred | DATA-PROV-8-2 |  |  |
| 03_DATA-CUMULATIVE#8.3 | supported_contract | active | DATA-PROV-8-3 | data-served-roots | exact |
| 03_DATA-CUMULATIVE#8.3[city311] | supported_contract | active | DATA-PROV-8-3 | data-served-roots | exact |
| 03_DATA-CUMULATIVE#8.3[gateway] | supported_contract | active | DATA-PROV-8-3 | data-served-roots | exact |
| 03_DATA-CUMULATIVE#8.3[documentation] | supported_contract | active | DATA-PROV-8-3 | data-served-roots | exact |
| 03_DATA-CUMULATIVE#8.3[system] | supported_contract | active | DATA-PROV-8-3 | data-served-roots | exact |
| 03_DATA-CUMULATIVE#8.3[compose] | supported_contract | active | DATA-PROV-8-3 | data-served-roots | exact |
| 03_DATA-CUMULATIVE#8.3[automation] | supported_contract | active | DATA-PROV-8-3 | data-served-roots | exact |
| 03_DATA-CUMULATIVE#8.3[federation] | supported_contract | active | DATA-PROV-8-3 | data-served-roots | exact |
| 03_DATA-CUMULATIVE#8.3[discovery] | supported_contract | active | DATA-PROV-8-3 | data-served-roots | exact |
| 03_DATA-CUMULATIVE#8.4 | supported_contract | active | DATA-PROV-8-4 | data-unserved-roots | exact |
| 03_DATA-CUMULATIVE#8.5 | supported_contract | partial, deferred | DATA-PROV-8-5, DATA-EXP-PROTECTED-00, DATA-EXP-PROTECTED-01, DATA-EXP-PROTECTED-02, DATA-EXP-PROTECTED-03, DATA-EXP-PROTECTED-04, DATA-EXP-PROTECTED-05, DATA-EXP-PROTECTED-06, DATA-EXP-PROTECTED-07, DATA-EXP-PROTECTED-08, DATA-EXP-PROTECTED-09 | data-served-roots | invariant |
| 03_DATA-CUMULATIVE#8.6 | supported_contract | deferred | DATA-PROV-8-6 |  |  |
| 03_DATA-CUMULATIVE#8.7 | supported_contract | deferred | DATA-PROV-8-7 |  |  |
| 03_DATA-CUMULATIVE#8.8 | supported_contract | deferred | DATA-PROV-8-8 |  |  |
| 03_DATA-CUMULATIVE#8.9 | supported_contract | deferred | DATA-PROV-8-9 |  |  |
| 03_DATA-CUMULATIVE#8.10 | supported_contract | deferred | DATA-PROV-8-10 |  |  |
| 03_DATA-CUMULATIVE#8.11 | supported_contract | deferred | DATA-PROV-8-11 |  |  |
| 03_DATA-CUMULATIVE#8.12 | supported_contract | deferred | DATA-PROV-8-12 |  |  |
| 03_DATA-CUMULATIVE#8.13 | supported_contract | deferred | DATA-PROV-8-13 |  |  |
| 03_DATA-CUMULATIVE#8.14 | supported_contract | deferred | DATA-PROV-8-14 |  |  |
| 03_DATA-CUMULATIVE#8.15 | supported_contract | deferred | DATA-PROV-8-15 |  |  |
| 03_DATA-CUMULATIVE#9.1 | supported_contract | deferred | DATA-PROV-9-1 |  |  |
| 03_DATA-CUMULATIVE#9.2 | supported_contract | deferred | DATA-PROV-9-2 |  |  |
| 03_DATA-CUMULATIVE#9.3 | supported_contract | deferred | DATA-PROV-9-3 |  |  |
| 03_DATA-CUMULATIVE#9.4 | supported_contract | deferred | DATA-PROV-9-4 |  |  |
| 03_DATA-CUMULATIVE#9.5 | supported_contract | deferred | DATA-PROV-9-5 |  |  |
| 03_DATA-CUMULATIVE#9.6 | supported_contract | deferred | DATA-PROV-9-6 |  |  |
| 03_DATA-CUMULATIVE#9.7 | supported_contract | deferred | DATA-PROV-9-7 |  |  |
| 03_DATA-CUMULATIVE#9.8 | supported_contract | deferred | DATA-PROV-9-8 |  |  |
| 03_DATA-CUMULATIVE#9.9 | supported_contract | deferred | DATA-PROV-9-9 |  |  |
| 03_DATA-CUMULATIVE#9.10 | supported_contract | partial, deferred | DATA-PROV-9-10, DATA-EXP-PROTECTED-01 | data-provision-9-10-route-boundary | exact, invariant |
| 03_DATA-CUMULATIVE#9.11 | supported_contract | deferred | DATA-PROV-9-11 |  |  |
| 03_DATA-CUMULATIVE#9.12 | supported_contract | deferred | DATA-PROV-9-12 |  |  |
| 03_DATA-CUMULATIVE#9.13 | supported_contract | deferred | DATA-PROV-9-13 |  |  |
| 03_DATA-CUMULATIVE#9.14 | supported_contract | deferred | DATA-PROV-9-14 |  |  |
| 03_DATA-CUMULATIVE#9.14(a) | supported_contract | deferred | DATA-PROV-9-14 |  |  |
| 03_DATA-CUMULATIVE#9.14(b) | supported_contract | deferred | DATA-PROV-9-14 |  |  |
| 03_DATA-CUMULATIVE#9.15 | supported_contract | deferred | DATA-PROV-9-15 |  |  |
| 03_DATA-CUMULATIVE#9.16 | supported_contract | deferred | DATA-PROV-9-16 |  |  |
| 03_DATA-CUMULATIVE#9.17 | supported_contract | deferred | DATA-PROV-9-17 |  |  |
| 03_DATA-CUMULATIVE#9.17(a) | supported_contract | deferred | DATA-PROV-9-17 |  |  |
| 03_DATA-CUMULATIVE#9.17(b) | supported_contract | deferred | DATA-PROV-9-17 |  |  |
| 03_DATA-CUMULATIVE#9.18 | supported_contract | deferred | DATA-PROV-9-18 |  |  |
| 03_DATA-CUMULATIVE#9.19 | supported_contract | deferred | DATA-PROV-9-19 |  |  |
| 03_DATA-CUMULATIVE#9.19(a) | supported_contract | deferred | DATA-PROV-9-19 |  |  |
| 03_DATA-CUMULATIVE#9.19(b) | supported_contract | deferred | DATA-PROV-9-19 |  |  |
| 03_DATA-CUMULATIVE#9.20 | supported_contract | deferred | DATA-PROV-9-20 |  |  |
| 03_DATA-CUMULATIVE#9.21 | supported_contract | deferred | DATA-PROV-9-21 |  |  |
| 03_DATA-CUMULATIVE#9.21(a) | supported_contract | deferred | DATA-PROV-9-21 |  |  |
| 03_DATA-CUMULATIVE#9.21(b) | supported_contract | deferred | DATA-PROV-9-21 |  |  |
| 03_DATA-CUMULATIVE#9.21(c) | supported_contract | deferred | DATA-PROV-9-21 |  |  |
| 03_DATA-CUMULATIVE#10.1 | supported_contract | deferred | DATA-PROV-10-1 |  |  |
| 03_DATA-CUMULATIVE#10.2 | supported_contract | deferred | DATA-PROV-10-2 |  |  |
| 03_DATA-CUMULATIVE#10.2(a) | supported_contract | deferred | DATA-PROV-10-2 |  |  |
| 03_DATA-CUMULATIVE#10.2(b) | supported_contract | deferred | DATA-PROV-10-2 |  |  |
| 03_DATA-CUMULATIVE#10.3 | supported_contract | deferred | DATA-PROV-10-3 |  |  |
| 03_DATA-CUMULATIVE#10.4 | supported_contract | deferred | DATA-PROV-10-4 |  |  |
| 03_DATA-CUMULATIVE#10.5 | supported_contract | deferred | DATA-PROV-10-5 |  |  |
| 03_DATA-CUMULATIVE#10.6 | supported_contract | deferred | DATA-PROV-10-6 |  |  |
| 03_DATA-CUMULATIVE#10.7 | supported_contract | deferred | DATA-PROV-10-7, DATA-EXP-PROTECTED-02 |  |  |
| 03_DATA-CUMULATIVE#10.8 | supported_contract | deferred | DATA-PROV-10-8 |  |  |
| 03_DATA-CUMULATIVE#10.9 | supported_contract | deferred | DATA-PROV-10-9 |  |  |
| 03_DATA-CUMULATIVE#10.9(a) | supported_contract | deferred | DATA-PROV-10-9 |  |  |
| 03_DATA-CUMULATIVE#10.9(b) | supported_contract | deferred | DATA-PROV-10-9 |  |  |
| 03_DATA-CUMULATIVE#10.10 | supported_contract | deferred | DATA-PROV-10-10 |  |  |
| 03_DATA-CUMULATIVE#11.1 | supported_contract | deferred | DATA-PROV-11-1, DATA-EXP-SINK-NEAR-PAST, DATA-EXP-SINK-NEAR-FUTURE, DATA-REGISTERED-SIGNED-SINK-LIFECYCLE |  |  |
| 03_DATA-CUMULATIVE#11.2 | supported_contract | deferred | DATA-PROV-11-2, DATA-EXP-SINK-MISSING, DATA-EXP-SINK-MISSING-SIGNATURE, DATA-EXP-SINK-INVALID-HEX, DATA-EXP-SINK-MISSING-TIMESTAMP, DATA-REGISTERED-SIGNED-SINK-LIFECYCLE |  |  |
| 03_DATA-CUMULATIVE#11.3 | supported_contract | deferred | DATA-PROV-11-3, DATA-EXP-SINK-INVALID, DATA-EXP-SINK-EXPIRED, DATA-EXP-SINK-FUTURE, DATA-EXP-SINK-TAMPERED, DATA-EXP-SINK-NEAR-PAST, DATA-EXP-SINK-NEAR-FUTURE, DATA-REGISTERED-SIGNED-SINK-LIFECYCLE |  |  |
| 03_DATA-CUMULATIVE#11.4 | supported_contract | deferred | DATA-PROV-11-4, DATA-EXP-SINK-INVALID, DATA-EXP-SINK-EXPIRED, DATA-EXP-SINK-FUTURE, DATA-EXP-SINK-TAMPERED, DATA-REGISTERED-SIGNED-SINK-LIFECYCLE |  |  |
| 03_DATA-CUMULATIVE#11.5 | supported_contract | deferred | DATA-PROV-11-5, DATA-EXP-SINK-INVALID, DATA-EXP-SINK-EXPIRED, DATA-EXP-SINK-FUTURE, DATA-EXP-SINK-TAMPERED, DATA-EXP-SINK-MISSING, DATA-EXP-SINK-MISSING-SIGNATURE, DATA-EXP-SINK-INVALID-HEX, DATA-EXP-SINK-MISSING-TIMESTAMP, DATA-REGISTERED-SIGNED-SINK-LIFECYCLE |  |  |
| 03_DATA-CUMULATIVE#11.6 | supported_contract | deferred | DATA-PROV-11-6, DATA-EXP-SINK-INVALID, DATA-EXP-SINK-EXPIRED, DATA-EXP-SINK-FUTURE, DATA-EXP-SINK-TAMPERED, DATA-EXP-SINK-NEAR-PAST, DATA-EXP-SINK-NEAR-FUTURE, DATA-REGISTERED-SIGNED-SINK-LIFECYCLE |  |  |
| 03_DATA-CUMULATIVE#11.7 | supported_contract | deferred | DATA-PROV-11-7 |  |  |
| 03_DATA-CUMULATIVE#11.8 | supported_contract | deferred | DATA-PROV-11-8 |  |  |
| 03_DATA-CUMULATIVE#11.9 | supported_contract | deferred | DATA-PROV-11-9 |  |  |
| 03_DATA-CUMULATIVE#11.10 | supported_contract | deferred | DATA-PROV-11-10, DATA-REGISTERED-SIGNED-SINK-LIFECYCLE |  |  |
| 03_DATA-CUMULATIVE#11.11 | supported_contract | deferred | DATA-PROV-11-11, DATA-REGISTERED-SIGNED-SINK-LIFECYCLE |  |  |
| 03_DATA-CUMULATIVE#11.12 | supported_contract | deferred | DATA-PROV-11-12, DATA-EXP-SINK-NEAR-PAST, DATA-EXP-SINK-NEAR-FUTURE, DATA-REGISTERED-SIGNED-SINK-LIFECYCLE |  |  |
| 03_DATA-CUMULATIVE#11.13 | supported_contract | deferred | DATA-PROV-11-13, DATA-REGISTERED-SIGNED-SINK-LIFECYCLE |  |  |
| 03_DATA-CUMULATIVE#11.14 | supported_contract | deferred | DATA-PROV-11-14 |  |  |
| 03_DATA-CUMULATIVE#11.15 | supported_contract | deferred | DATA-PROV-11-15, DATA-EXP-PROTECTED-03 |  |  |
| 03_DATA-CUMULATIVE#11.16 | supported_contract | deferred | DATA-PROV-11-16 |  |  |
| 03_DATA-CUMULATIVE#11.16(a) | supported_contract | deferred | DATA-PROV-11-16 |  |  |
| 03_DATA-CUMULATIVE#11.16(b) | supported_contract | deferred | DATA-PROV-11-16 |  |  |
| 03_DATA-CUMULATIVE#12.1 | supported_contract | deferred | DATA-PROV-12-1, DATA-REGISTERED-OAUTH-EXPORT-BASIC |  |  |
| 03_DATA-CUMULATIVE#12.2 | supported_contract | deferred | DATA-PROV-12-2 |  |  |
| 03_DATA-CUMULATIVE#12.3 | supported_contract | deferred | DATA-PROV-12-3 |  |  |
| 03_DATA-CUMULATIVE#12.4 | supported_contract | deferred | DATA-PROV-12-4 |  |  |
| 03_DATA-CUMULATIVE#12.5 | supported_contract | deferred | DATA-PROV-12-5 |  |  |
| 03_DATA-CUMULATIVE#12.6 | supported_contract | deferred | DATA-PROV-12-6 |  |  |
| 03_DATA-CUMULATIVE#12.7 | supported_contract | deferred | DATA-PROV-12-7 |  |  |
| 03_DATA-CUMULATIVE#12.8 | supported_contract | deferred | DATA-PROV-12-8 |  |  |
| 03_DATA-CUMULATIVE#12.9 | supported_contract | deferred | DATA-PROV-12-9 |  |  |
| 03_DATA-CUMULATIVE#12.10 | supported_contract | deferred | DATA-PROV-12-10 |  |  |
| 03_DATA-CUMULATIVE#12.11 | supported_contract | deferred | DATA-PROV-12-11 |  |  |
| 03_DATA-CUMULATIVE#12.12 | unresolved_reference |  |  |  |  |
| 03_DATA-CUMULATIVE#12.12(a) | supported_contract | deferred | DATA-CURRENT-12-12-a |  |  |
| 03_DATA-CUMULATIVE#12.12(b) | supported_contract | deferred | DATA-CURRENT-12-12-b |  |  |
| 03_DATA-CUMULATIVE#12.13 | supported_contract | deferred | DATA-PROV-12-13 |  |  |
| 03_DATA-CUMULATIVE#12.14 | supported_contract | deferred | DATA-PROV-12-14, DATA-EXP-PROTECTED-04, DATA-EXP-PROTECTED-05, DATA-EXP-PROTECTED-06 |  |  |
| 03_DATA-CUMULATIVE#12.15 | supported_contract | deferred | DATA-PROV-12-15 |  |  |
| 03_DATA-CUMULATIVE#12.16 | supported_contract | deferred | DATA-PROV-12-16 |  |  |
| 03_DATA-CUMULATIVE#13.1 | supported_contract | deferred | DATA-PROV-13-1, DATA-REGISTERED-OAUTH-EXPORT-BASIC |  |  |
| 03_DATA-CUMULATIVE#13.2 | supported_contract | deferred | DATA-PROV-13-2, DATA-REGISTERED-OAUTH-EXPORT-BASIC |  |  |
| 03_DATA-CUMULATIVE#13.3 | supported_contract | deferred | DATA-PROV-13-3, DATA-REGISTERED-OAUTH-EXPORT-BASIC |  |  |
| 03_DATA-CUMULATIVE#13.4 | supported_contract | deferred | DATA-PROV-13-4 |  |  |
| 03_DATA-CUMULATIVE#13.5 | supported_contract | deferred | DATA-PROV-13-5 |  |  |
| 03_DATA-CUMULATIVE#13.6 | supported_contract | deferred | DATA-PROV-13-6 |  |  |
| 03_DATA-CUMULATIVE#13.7 | supported_contract | deferred | DATA-PROV-13-7, DATA-REGISTERED-OAUTH-EXPORT-BASIC |  |  |
| 03_DATA-CUMULATIVE#13.8 | supported_contract | deferred | DATA-PROV-13-8 |  |  |
| 03_DATA-CUMULATIVE#13.9 | supported_contract | deferred | DATA-PROV-13-9 |  |  |
| 03_DATA-CUMULATIVE#13.10 | supported_contract | deferred | DATA-PROV-13-10 |  |  |
| 03_DATA-CUMULATIVE#13.11 | supported_contract | deferred | DATA-PROV-13-11 |  |  |
| 03_DATA-CUMULATIVE#13.12 | supported_contract | deferred | DATA-CURRENT-13-12 |  |  |
| 03_DATA-CUMULATIVE#13.13 | supported_contract | deferred | DATA-CURRENT-13-13 |  |  |
| 03_DATA-CUMULATIVE#13.14 | supported_contract | deferred | DATA-PROV-13-14 |  |  |
| 03_DATA-CUMULATIVE#13.15 | supported_contract | deferred | DATA-PROV-13-15 |  |  |
| 03_DATA-CUMULATIVE#13.16 | supported_contract | deferred | DATA-PROV-13-16 |  |  |
| 03_DATA-CUMULATIVE#13.16(a) | supported_contract | deferred | DATA-PROV-13-16 |  |  |
| 03_DATA-CUMULATIVE#13.16(b) | supported_contract | deferred | DATA-PROV-13-16 |  |  |
| 03_DATA-CUMULATIVE#13.16(c) | supported_contract | deferred | DATA-PROV-13-16 |  |  |
| 03_DATA-CUMULATIVE#14.1 | supported_contract | deferred | DATA-CURRENT-14-1 |  |  |
| 03_DATA-CUMULATIVE#14.2 | supported_contract | deferred | DATA-PROV-14-2 |  |  |
| 03_DATA-CUMULATIVE#14.3 | supported_contract | deferred | DATA-PROV-14-3 |  |  |
| 03_DATA-CUMULATIVE#14.4 | supported_contract | deferred | DATA-PROV-14-4 |  |  |
| 03_DATA-CUMULATIVE#14.5 | supported_contract | deferred | DATA-PROV-14-5 |  |  |
| 03_DATA-CUMULATIVE#14.6 | supported_contract | deferred | DATA-PROV-14-6 |  |  |
| 03_DATA-CUMULATIVE#14.7 | supported_contract | deferred | DATA-PROV-14-7 |  |  |
| 03_DATA-CUMULATIVE#14.8 | supported_contract | deferred | DATA-PROV-14-8 |  |  |
| 03_DATA-CUMULATIVE#14.9 | supported_contract | partial, deferred | DATA-PROV-14-9, DATA-EXP-PROTECTED-08 | data-provision-14-9-route-boundary | exact, invariant |
| 03_DATA-CUMULATIVE#14.10 | supported_contract | partial, deferred | DATA-PROV-14-10, DATA-EXP-PROTECTED-07 | data-provision-14-10-route-boundary | exact, invariant |
| 03_DATA-CUMULATIVE#15.1 | supported_contract | deferred | DATA-PROV-15-1 |  |  |
| 03_DATA-CUMULATIVE#15.2 | supported_contract | deferred | DATA-PROV-15-2 |  |  |
| 03_DATA-CUMULATIVE#15.3 | supported_contract | deferred | DATA-PROV-15-3 |  |  |
| 03_DATA-CUMULATIVE#15.4 | supported_contract | deferred | DATA-PROV-15-4 |  |  |
| 03_DATA-CUMULATIVE#15.5 | supported_contract | deferred | DATA-PROV-15-5 |  |  |
| 03_DATA-CUMULATIVE#15.6 | supported_contract | deferred | DATA-PROV-15-6 |  |  |
| 03_DATA-CUMULATIVE#15.7 | supported_contract | deferred | DATA-PROV-15-7 |  |  |
| 03_DATA-CUMULATIVE#16.1 | supported_contract | partial, deferred | DATA-PROV-16-1, DATA-EXP-DOCS-STABILITY, DATA-EXP-DOCS-OPERATION-00, DATA-EXP-DOCS-OPERATION-01, DATA-EXP-DOCS-OPERATION-02, DATA-EXP-DOCS-OPERATION-03, DATA-EXP-DOCS-OPERATION-04, DATA-EXP-DOCS-OPERATION-05, DATA-EXP-DOCS-OPERATION-06, DATA-EXP-DOCS-OPERATION-07, DATA-EXP-DOCS-OPERATION-08, DATA-EXP-DOCS-OPERATION-09 | data-api-documentation | exact, invariant |
| 03_DATA-CUMULATIVE#16.2 | supported_contract | deferred | DATA-PROV-16-2, DATA-EXP-DOCS-OPERATION-00, DATA-EXP-DOCS-OPERATION-01, DATA-EXP-DOCS-OPERATION-02, DATA-EXP-DOCS-OPERATION-03, DATA-EXP-DOCS-OPERATION-04, DATA-EXP-DOCS-OPERATION-05, DATA-EXP-DOCS-OPERATION-06, DATA-EXP-DOCS-OPERATION-07, DATA-EXP-DOCS-OPERATION-08, DATA-EXP-DOCS-OPERATION-09 |  |  |
| 03_DATA-CUMULATIVE#16.3 | supported_contract | deferred | DATA-PROV-16-3 |  |  |
| 03_DATA-CUMULATIVE#16.4 | supported_contract | active | DATA-PROV-16-4 | data-api-documentation | invariant |
| 03_DATA-CUMULATIVE#16.5 | supported_contract | deferred | DATA-PROV-16-5, DATA-EXP-DOCS-STABILITY |  |  |
| 03_DATA-CUMULATIVE#16.6 | supported_contract | deferred | DATA-PROV-16-6 |  |  |
| 03_DATA-CUMULATIVE#17.1 | supported_contract | active | DATA-PROV-17-1 | data-delivery-and-health | invariant |
| 03_DATA-CUMULATIVE#17.2 | supported_contract | deferred | DATA-PROV-17-2, DATA-EXP-DELIVERY-DECLARATION |  |  |
| 03_DATA-CUMULATIVE#17.3 | supported_contract | deferred | DATA-PROV-17-3 |  |  |
| 03_DATA-CUMULATIVE#17.4 | supported_contract | deferred | DATA-PROV-17-4 |  |  |
| 03_DATA-CUMULATIVE#17.5 | supported_contract | deferred | DATA-PROV-17-5 |  |  |
| 03_DATA-CUMULATIVE#17.6 | supported_contract | deferred | DATA-PROV-17-6 |  |  |
| 03_DATA-CUMULATIVE#17.7 | supported_contract | deferred | DATA-PROV-17-7 |  |  |
| 03_DATA-CUMULATIVE#17.8 | supported_contract | deferred | DATA-PROV-17-8, DATA-EXP-DELIVERY-DECLARATION |  |  |
| 03_DATA-CUMULATIVE#17.9 | supported_contract | deferred | DATA-PROV-17-9 |  |  |
| 03_DATA-CUMULATIVE#17.10 | supported_contract | deferred | DATA-PROV-17-10 |  |  |
| 03_DATA-CUMULATIVE#18.1 | implementation_choice |  |  |  |  |
| 03_DATA-CUMULATIVE#18.2 | implementation_choice |  |  |  |  |
| 03_DATA-CUMULATIVE#18.3 | implementation_choice |  |  |  |  |
| 03_DATA-CUMULATIVE#18.4 | implementation_choice |  |  |  |  |
| 03_DATA-CUMULATIVE#18.5 | implementation_choice |  |  |  |  |
| 03_DATA-CUMULATIVE#18.6 | implementation_choice |  |  |  |  |
| 03_DATA-CUMULATIVE#18.7 | implementation_choice |  |  |  |  |
| 03_DATA-CUMULATIVE#18.8 | implementation_choice |  |  |  |  |
| 03_DATA-CUMULATIVE#18.9 | supported_contract | deferred | DATA-PROV-18-9 |  |  |
| 03_DATA-CUMULATIVE#18.10 | implementation_choice |  |  |  |  |
| 03_DATA-CUMULATIVE#18.11 | implementation_choice |  |  |  |  |
| 04_CMP-CUMULATIVE#1.1 | inherited_contract | partial | FND-SOURCE-DELIVERY | inherited-regression-smoke | invariant |
| 04_CMP-CUMULATIVE#1.2 | continuity_rule |  |  |  |  |
| 04_CMP-CUMULATIVE#1.3 | authoring_constraint |  |  |  |  |
| 04_CMP-CUMULATIVE#1.4 | authoring_constraint |  |  |  |  |
| 04_CMP-CUMULATIVE#2.1 | inherited_contract | deferred | SYS-SOURCE-BUILD-PROVENANCE |  |  |
| 04_CMP-CUMULATIVE#2.2 | inherited_contract | deferred | SYS-BUILD-INPUT-CONTAINMENT |  |  |
| 04_CMP-CUMULATIVE#2.3 | inherited_contract | partial | SYS-FUTURE-CONFIGURATION-INDEPENDENCE | core-baseline-health | exact |
| 04_CMP-CUMULATIVE#2.4 | inherited_contract | deferred | SYS-INITIALIZATION-HEALTH-GATE |  |  |
| 04_CMP-CUMULATIVE#2.5 | inherited_contract | partial | FND-HEALTH-BUILD-IDENTITY-SECRECY | base-healthy-secrecy, inherited-regression-smoke | invariant |
| 04_CMP-CUMULATIVE#2.6 | inherited_contract | deferred | SYS-OUTAGE-HEALTH-SECRECY |  |  |
| 04_CMP-CUMULATIVE#2.7 | inherited_contract | deferred | SYS-PUBLIC-ERROR-SECRECY |  |  |
| 04_CMP-CUMULATIVE#2.8 | inherited_contract | deferred | SYS-ORDINARY-LOG-SECRECY |  |  |
| 04_CMP-CUMULATIVE#2.9 | authoring_constraint | deferred | SYS-METRICS-ROUTE-LABEL |  |  |
| 04_CMP-CUMULATIVE#2.9(a) | inherited_contract | deferred | SYS-METRICS-ROUTE-LABEL |  |  |
| 04_CMP-CUMULATIVE#2.9(b) | inherited_contract | deferred | SYS-METRICS-ROUTE-LABEL |  |  |
| 04_CMP-CUMULATIVE#2.10 | inherited_contract | deferred | SYS-METRICS-SECRECY |  |  |
| 04_CMP-CUMULATIVE#2.11 | supported_contract | deferred | CMP-PROVISIONING-IDEMPOTENCE |  |  |
| 04_CMP-CUMULATIVE#2.12 | inherited_contract | deferred | SYS-CONFIGURATION-DIAGNOSTIC-SECRECY |  |  |
| 04_CMP-CUMULATIVE#2.13 | authoring_constraint | deferred | SYS-PRODUCT-API-SECRET-SECRECY, SYS-ORDINARY-LOG-SECRECY, SYS-METRICS-SECRECY, SYS-AUDIT-SECRECY |  |  |
| 04_CMP-CUMULATIVE#2.13(a) | inherited_contract | deferred | SYS-PRODUCT-API-SECRET-SECRECY |  |  |
| 04_CMP-CUMULATIVE#2.13(b) | inherited_contract | deferred | SYS-ORDINARY-LOG-SECRECY |  |  |
| 04_CMP-CUMULATIVE#2.13(c) | inherited_contract | deferred | SYS-METRICS-SECRECY |  |  |
| 04_CMP-CUMULATIVE#2.13(d) | inherited_contract | deferred | SYS-AUDIT-SECRECY |  |  |
| 04_CMP-CUMULATIVE#2.14 | authoring_constraint | deferred | SYS-PRODUCT-API-SECRET-SECRECY, SYS-ORDINARY-LOG-SECRECY, SYS-METRICS-SECRECY, SYS-AUDIT-SECRECY |  |  |
| 04_CMP-CUMULATIVE#2.15 | inherited_contract | deferred | DATA-PROV-2-15 |  |  |
| 04_CMP-CUMULATIVE#2.16 | inherited_contract | deferred | SYS-SERVER-AUTHORITY-ENFORCEMENT |  |  |
| 04_CMP-CUMULATIVE#2.17 | inherited_contract | partial | DATA-PROV-2-17 | data-served-roots | exact |
| 04_CMP-CUMULATIVE#2.18 | inherited_contract | deferred | DATA-PROV-2-18 |  |  |
| 04_CMP-CUMULATIVE#2.19 | inherited_contract | deferred | DATA-PROV-2-19 |  |  |
| 04_CMP-CUMULATIVE#2.20 | supported_contract | deferred | CMP-RECORD-SCOPE-ENFORCEMENT |  |  |
| 04_CMP-CUMULATIVE#2.21 | supported_contract | deferred | CMP-FILTER-ERROR-DISTINCTION |  |  |
| 04_CMP-CUMULATIVE#2.22 | supported_contract | deferred | CMP-RECORD-EVENT-COMMIT |  |  |
| 04_CMP-CUMULATIVE#2.23 | supported_contract | active | CMP-RECORD-VALIDATION-ATOMICITY | cmp-record-validation-and-atomicity, cmp-record-lifecycle-and-concurrency | exact, invariant |
| 04_CMP-CUMULATIVE#2.24 | inherited_contract | deferred | FND-BUNDLED-ANNEX-CONTENT |  |  |
| 04_CMP-CUMULATIVE#2.25 | authoring_constraint |  |  |  |  |
| 04_CMP-CUMULATIVE#3.1 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#3.1 | supported_contract | active | CMP-ATTACHMENT-STORE-PATH | cmp-attachment-deployment-config | invariant |
| 04_CMP-CUMULATIVE#3.1 | supported_contract | active | CMP-ATTACHMENT-MAX-BYTES | cmp-attachment-deployment-config | invariant |
| 04_CMP-CUMULATIVE#3.2 | supported_contract | partial | CMP-STARTUP-INPUT-VALIDATION | cmp-startup-invalid-attachment-limit | invariant |
| 04_CMP-CUMULATIVE#3.3 | supported_contract | partial | CMP-STARTUP-INPUT-VALIDATION | cmp-startup-invalid-attachment-limit | invariant |
| 04_CMP-CUMULATIVE#3.4 | supported_contract | deferred | CMP-ATTACHMENT-STORE-DIRECTORY |  |  |
| 04_CMP-CUMULATIVE#3.5 | supported_contract | deferred | CMP-ATTACHMENT-STORE-HEALTH |  |  |
| 04_CMP-CUMULATIVE#3.6 | supported_contract | active | CMP-ATTACHMENT-NAMED-VOLUME | cmp-attachment-deployment-config | invariant |
| 04_CMP-CUMULATIVE#4.1 | supported_contract | active | CMP-NAMESPACE-MODEL | cmp-module-schema-and-admin-api, cmp-record-lifecycle-and-concurrency, cmp-namespace-admin-and-staff-api, cmp-namespace-slug-boundaries | relational, invariant |
| 04_CMP-CUMULATIVE#4.2 | supported_contract | active | CMP-NAMESPACE-MODEL | cmp-module-schema-and-admin-api, cmp-record-lifecycle-and-concurrency, cmp-namespace-admin-and-staff-api, cmp-namespace-slug-boundaries | relational, invariant |
| 04_CMP-CUMULATIVE#4.3 | supported_contract | active | CMP-NAMESPACE-SLUG-VALIDATION | cmp-namespace-slug-boundaries | exact, invariant |
| 04_CMP-CUMULATIVE#4.4 | supported_contract | active | CMP-NAMESPACE-SLUG-VALIDATION | cmp-namespace-slug-boundaries | exact, invariant |
| 04_CMP-CUMULATIVE#4.5 | supported_contract | active | CMP-NAMESPACE-STAFF-LIST | cmp-namespace-admin-and-staff-api | exact, invariant |
| 04_CMP-CUMULATIVE#4.6 | supported_contract | active | CMP-NAMESPACE-ADMIN-API | cmp-namespace-admin-and-staff-api | exact, invariant, alternative |
| 04_CMP-CUMULATIVE#4.7 | supported_contract | active | CMP-NAMESPACE-DELETE-INTEGRITY | cmp-namespace-delete-integrity | exact, invariant |
| 04_CMP-CUMULATIVE#4.8 | supported_contract | active | CMP-DISABLED-NAMESPACE-RECORD-BLOCK | cmp-disabled-namespace-record-boundary | exact, invariant |
| 04_CMP-CUMULATIVE#4.9 | supported_contract | deferred | CMP-NAMESPACE-APPLICATION-ASSOCIATION |  |  |
| 04_CMP-CUMULATIVE#4.10 | supported_contract | deferred | CMP-APPLICATION-ACCESS-LIST |  |  |
| 04_CMP-CUMULATIVE#4.11 | supported_contract | deferred | CMP-APPLICATION-ACCESS-LIST |  |  |
| 04_CMP-CUMULATIVE#4.12 | supported_contract | deferred | CMP-APPLICATION-ACCESS-LIST |  |  |
| 04_CMP-CUMULATIVE#4.13 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#5.1 | supported_contract | active | CMP-MODULE-FIELD-SCHEMA | cmp-module-schema-and-admin-api, cmp-record-lifecycle-and-concurrency | exact, invariant, alternative, relational |
| 04_CMP-CUMULATIVE#5.2 | supported_contract | active | CMP-MODULE-FIELD-SCHEMA | cmp-module-schema-and-admin-api, cmp-record-lifecycle-and-concurrency | exact, invariant, alternative, relational |
| 04_CMP-CUMULATIVE#5.3 | supported_contract | active | CMP-MODULE-FIELD-SCHEMA | cmp-module-schema-and-admin-api, cmp-record-lifecycle-and-concurrency | exact, invariant, alternative, relational |
| 04_CMP-CUMULATIVE#5.4 | supported_contract | active | CMP-MODULE-FIELD-SCHEMA | cmp-module-schema-and-admin-api, cmp-record-lifecycle-and-concurrency | exact, invariant, alternative, relational |
| 04_CMP-CUMULATIVE#5.5 | supported_contract | active | CMP-MODULE-FIELD-SCHEMA | cmp-module-schema-and-admin-api, cmp-record-lifecycle-and-concurrency | exact, invariant, alternative, relational |
| 04_CMP-CUMULATIVE#5.6 | supported_contract | active | CMP-MODULE-FIELD-SCHEMA | cmp-module-schema-and-admin-api, cmp-record-lifecycle-and-concurrency | exact, invariant, alternative, relational |
| 04_CMP-CUMULATIVE#5.7 | supported_contract | active | CMP-MODULE-FIELD-SCHEMA | cmp-module-schema-and-admin-api, cmp-record-lifecycle-and-concurrency | exact, invariant, alternative, relational |
| 04_CMP-CUMULATIVE#5.8 | supported_contract | active | CMP-MODULE-FIELD-SCHEMA | cmp-module-schema-and-admin-api, cmp-record-lifecycle-and-concurrency | exact, invariant, alternative, relational |
| 04_CMP-CUMULATIVE#5.9 | supported_contract | active | CMP-MODULE-FIELD-SCHEMA | cmp-module-schema-and-admin-api, cmp-record-lifecycle-and-concurrency | exact, invariant, alternative, relational |
| 04_CMP-CUMULATIVE#5.10 | supported_contract | active | CMP-MODULE-ADMIN-API | cmp-module-schema-and-admin-api, cmp-record-lifecycle-and-concurrency, cmp-field-evolution-preserves-record-values | exact, invariant, alternative |
| 04_CMP-CUMULATIVE#5.11 | supported_contract | active | CMP-FIELD-EVOLUTION-PRESERVATION | cmp-field-evolution-preserves-record-values | exact, invariant |
| 04_CMP-CUMULATIVE#5.12 | supported_contract | active | CMP-FIELD-EVOLUTION-PRESERVATION | cmp-field-evolution-preserves-record-values | exact, invariant |
| 04_CMP-CUMULATIVE#5.13 | supported_contract | active | CMP-INACTIVE-FIELD-WRITE-SEMANTICS | cmp-field-evolution-preserves-record-values | invariant |
| 04_CMP-CUMULATIVE#5.14 | supported_contract | active | CMP-FIELD-EVOLUTION-PRESERVATION | cmp-field-evolution-preserves-record-values | exact, invariant |
| 04_CMP-CUMULATIVE#5.15 | supported_contract | deferred | CMP-FIELD-DESTRUCTIVE-CHANGE-GUARD |  |  |
| 04_CMP-CUMULATIVE#5.16 | supported_contract | deferred | CMP-FIELD-DESTRUCTIVE-CHANGE-GUARD |  |  |
| 04_CMP-CUMULATIVE#5.17 | supported_contract | deferred | CMP-FIELD-DESTRUCTIVE-CHANGE-GUARD |  |  |
| 04_CMP-CUMULATIVE#5.18 | supported_contract | deferred | CMP-MODULE-CHANGE-ATOMICITY |  |  |
| 04_CMP-CUMULATIVE#5.19 | supported_contract | deferred | CMP-MODULE-CHANGE-AUDIT |  |  |
| 04_CMP-CUMULATIVE#5.20 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#5.21 | implementation_choice |  |  |  |  |
| 04_CMP-CUMULATIVE#5.22 | authoring_constraint | active | CMP-STRING-LENGTH-VALIDATION | cmp-record-validation-and-atomicity | exact, invariant |
| 04_CMP-CUMULATIVE#5.22(a) | supported_contract | active | CMP-STRING-LENGTH-VALIDATION | cmp-record-validation-and-atomicity | exact, invariant |
| 04_CMP-CUMULATIVE#5.22(b) | supported_contract | active | CMP-STRING-LENGTH-VALIDATION | cmp-record-validation-and-atomicity | exact, invariant |
| 04_CMP-CUMULATIVE#5.23 | authoring_constraint | active | CMP-INACTIVE-FIELD-WRITE-SEMANTICS | cmp-field-evolution-preserves-record-values | invariant |
| 04_CMP-CUMULATIVE#5.23(a) | supported_contract | active | CMP-INACTIVE-FIELD-WRITE-SEMANTICS | cmp-field-evolution-preserves-record-values | invariant |
| 04_CMP-CUMULATIVE#5.23(b) | supported_contract | active | CMP-INACTIVE-FIELD-WRITE-SEMANTICS | cmp-field-evolution-preserves-record-values | invariant |
| 04_CMP-CUMULATIVE#6.1 | supported_contract | active | CMP-REQUIRED-FIELD-VALIDATION | cmp-record-validation-and-atomicity, cmp-record-lifecycle-and-concurrency | exact, invariant |
| 04_CMP-CUMULATIVE#6.2 | supported_contract | active | CMP-REQUIRED-FIELD-VALIDATION | cmp-record-validation-and-atomicity, cmp-record-lifecycle-and-concurrency | exact, invariant |
| 04_CMP-CUMULATIVE#6.3 | supported_contract | partial | CMP-FIELD-FORMAT-RANGE-VALIDATION | cmp-record-validation-and-atomicity | invariant |
| 04_CMP-CUMULATIVE#6.4 | supported_contract | partial | CMP-FIELD-FORMAT-RANGE-VALIDATION | cmp-record-validation-and-atomicity | invariant |
| 04_CMP-CUMULATIVE#6.5 | supported_contract | active | CMP-SELECT-VOCABULARY-VALIDATION | cmp-record-validation-and-atomicity | invariant |
| 04_CMP-CUMULATIVE#6.6 | supported_contract | active | CMP-SELECT-VOCABULARY-VALIDATION | cmp-record-validation-and-atomicity | invariant |
| 04_CMP-CUMULATIVE#6.7 | supported_contract | deferred | CMP-FIELD-UNIQUENESS-CARDINALITY |  |  |
| 04_CMP-CUMULATIVE#6.8 | supported_contract | deferred | CMP-FIELD-UNIQUENESS-CARDINALITY |  |  |
| 04_CMP-CUMULATIVE#6.9 | supported_contract | deferred | CMP-REFERENCE-FIELD-VALIDATION |  |  |
| 04_CMP-CUMULATIVE#6.10 | supported_contract | deferred | CMP-REFERENCE-FIELD-VALIDATION |  |  |
| 04_CMP-CUMULATIVE#6.11 | supported_contract | active | CMP-RECORD-VALIDATION-ATOMICITY | cmp-record-validation-and-atomicity, cmp-record-lifecycle-and-concurrency | exact, invariant |
| 04_CMP-CUMULATIVE#6.12 | supported_contract | active | CMP-RECORD-VALIDATION-ATOMICITY | cmp-record-validation-and-atomicity, cmp-record-lifecycle-and-concurrency | exact, invariant |
| 04_CMP-CUMULATIVE#6.13 | supported_contract | active | CMP-VALIDATION-ERROR-ORDER | cmp-record-validation-and-atomicity | invariant |
| 04_CMP-CUMULATIVE#6.14 | supported_contract | active | CMP-VALIDATION-ERROR-PATH | cmp-record-lifecycle-and-concurrency, cmp-record-validation-and-atomicity | invariant |
| 04_CMP-CUMULATIVE#7.1 | supported_contract | active | CMP-RECORD-CRUD-API | cmp-record-lifecycle-and-concurrency, cmp-field-evolution-preserves-record-values | exact, alternative |
| 04_CMP-CUMULATIVE#7.2 | supported_contract | active | CMP-RECORD-CRUD-API | cmp-record-lifecycle-and-concurrency, cmp-field-evolution-preserves-record-values | exact, alternative |
| 04_CMP-CUMULATIVE#7.3 | supported_contract | active | CMP-RECORD-IDENTITY-PATCH | cmp-record-lifecycle-and-concurrency | invariant, relational |
| 04_CMP-CUMULATIVE#7.4 | supported_contract | active | CMP-RECORD-IDENTITY-PATCH | cmp-record-lifecycle-and-concurrency | invariant, relational |
| 04_CMP-CUMULATIVE#7.5 | supported_contract | active | CMP-RECORD-IDENTITY-PATCH | cmp-record-lifecycle-and-concurrency | invariant, relational |
| 04_CMP-CUMULATIVE#7.6 | supported_contract | deferred | CMP-RECORD-EVENT-COMMIT |  |  |
| 04_CMP-CUMULATIVE#7.7 | supported_contract | active | CMP-RECORD-READ-FIELDS | cmp-record-lifecycle-and-concurrency, cmp-field-evolution-preserves-record-values | invariant |
| 04_CMP-CUMULATIVE#7.8 | supported_contract | active | CMP-RECORD-DELETION-VISIBILITY | cmp-record-lifecycle-and-concurrency | exact, invariant |
| 04_CMP-CUMULATIVE#7.9 | supported_contract | active | CMP-RECORD-DELETION-AUDIT | cmp-record-lifecycle-and-concurrency | invariant |
| 04_CMP-CUMULATIVE#7.10 | supported_contract | active | CMP-DISABLED-NAMESPACE-RECORD-BLOCK | cmp-disabled-namespace-record-boundary | exact, invariant |
| 04_CMP-CUMULATIVE#7.11 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#8.1 | supported_contract | partial | CMP-RECORD-REVISION-HISTORY | cmp-record-lifecycle-and-concurrency | invariant, exact |
| 04_CMP-CUMULATIVE#8.2 | supported_contract | partial | CMP-RECORD-REVISION-HISTORY | cmp-record-lifecycle-and-concurrency | invariant, exact |
| 04_CMP-CUMULATIVE#8.3 | supported_contract | partial | CMP-RECORD-REVISION-HISTORY | cmp-record-lifecycle-and-concurrency | invariant, exact |
| 04_CMP-CUMULATIVE#8.4 | supported_contract | partial | CMP-RECORD-REVISION-HISTORY | cmp-record-lifecycle-and-concurrency | invariant, exact |
| 04_CMP-CUMULATIVE#8.5 | supported_contract | partial | CMP-RECORD-REVISION-HISTORY | cmp-record-lifecycle-and-concurrency | invariant, exact |
| 04_CMP-CUMULATIVE#8.6 | supported_contract | active | CMP-RECORD-EXPECTED-VERSION | cmp-record-lifecycle-and-concurrency | alternative, exact, invariant |
| 04_CMP-CUMULATIVE#8.7 | supported_contract | active | CMP-RECORD-EXPECTED-VERSION | cmp-record-lifecycle-and-concurrency | alternative, exact, invariant |
| 04_CMP-CUMULATIVE#8.8 | supported_contract | active | CMP-RECORD-EXPECTED-VERSION | cmp-record-lifecycle-and-concurrency | alternative, exact, invariant |
| 04_CMP-CUMULATIVE#8.9 | supported_contract | active | CMP-RECORD-STALE-WRITE-INTEGRITY | cmp-record-lifecycle-and-concurrency | invariant |
| 04_CMP-CUMULATIVE#8.10 | supported_contract | active | CMP-RECORD-STALE-WRITE-INTEGRITY | cmp-record-lifecycle-and-concurrency | invariant |
| 04_CMP-CUMULATIVE#8.11 | supported_contract | active | CMP-RECORD-VERSION-INCREMENT | cmp-record-lifecycle-and-concurrency | invariant |
| 04_CMP-CUMULATIVE#9.1 | supported_contract | deferred | CMP-MODULE-PERMISSION-RULES |  |  |
| 04_CMP-CUMULATIVE#9.2 | implementation_choice |  |  |  |  |
| 04_CMP-CUMULATIVE#9.3 | supported_contract | deferred | CMP-MODULE-PERMISSION-RULES |  |  |
| 04_CMP-CUMULATIVE#9.4 | supported_contract | deferred | CMP-RECORD-SCOPE-ENFORCEMENT |  |  |
| 04_CMP-CUMULATIVE#9.5 | supported_contract | deferred | CMP-RECORD-SCOPE-ENFORCEMENT |  |  |
| 04_CMP-CUMULATIVE#9.6 | supported_contract | deferred | CMP-RECORD-SCOPE-ENFORCEMENT |  |  |
| 04_CMP-CUMULATIVE#9.7 | supported_contract | deferred | CMP-RECORD-SCOPE-ENFORCEMENT |  |  |
| 04_CMP-CUMULATIVE#9.8 | supported_contract | deferred | CMP-PERMISSION-CHANGE-EFFECTIVE |  |  |
| 04_CMP-CUMULATIVE#9.9 | supported_contract | deferred | CMP-PERMISSION-ADMIN-API |  |  |
| 04_CMP-CUMULATIVE#9.10 | supported_contract | deferred | CMP-PERMISSION-CHANGE-AUDIT |  |  |
| 04_CMP-CUMULATIVE#9.11 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#10.1 | supported_contract | partial | CMP-RECORD-LIST-SHAPE | cmp-record-lifecycle-and-concurrency | exact, invariant |
| 04_CMP-CUMULATIVE#10.2 | supported_contract | partial | CMP-RECORD-LIST-SHAPE | cmp-record-lifecycle-and-concurrency | exact, invariant |
| 04_CMP-CUMULATIVE#10.3 | supported_contract | partial | CMP-RECORD-LIST-SHAPE | cmp-record-lifecycle-and-concurrency | exact, invariant |
| 04_CMP-CUMULATIVE#10.4 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#10.5 | supported_contract | deferred | CMP-FILTER-FIELD-VALIDATION |  |  |
| 04_CMP-CUMULATIVE#10.6 | supported_contract | deferred | CMP-RECORD-LIST-PAGING |  |  |
| 04_CMP-CUMULATIVE#10.7 | supported_contract | deferred | CMP-RECORD-LIST-PAGING |  |  |
| 04_CMP-CUMULATIVE#10.8 | supported_contract | deferred | CMP-RECORD-LIST-SORTING |  |  |
| 04_CMP-CUMULATIVE#10.9 | supported_contract | deferred | CMP-FILTER-FIELD-VALIDATION |  |  |
| 04_CMP-CUMULATIVE#10.10 | supported_contract | deferred | CMP-RECORD-LIST-SORTING |  |  |
| 04_CMP-CUMULATIVE#10.11 | supported_contract | deferred | CMP-RECORD-LIST-PAGING |  |  |
| 04_CMP-CUMULATIVE#10.12 | supported_contract | deferred | CMP-RECORD-LIST-PAGING |  |  |
| 04_CMP-CUMULATIVE#10.13 | authoring_constraint | partial, deferred | CMP-RECORD-LIST-SHAPE, CMP-FILTER-FIELD-VALIDATION | cmp-record-lifecycle-and-concurrency | exact, invariant |
| 04_CMP-CUMULATIVE#10.14 | supported_contract | deferred | CMP-FILE-FIELD-FILTER |  |  |
| 04_CMP-CUMULATIVE#10.15 | authoring_constraint | partial | CMP-RECORD-LIST-SHAPE | cmp-record-lifecycle-and-concurrency | exact, invariant |
| 04_CMP-CUMULATIVE#10.16 | supported_contract | partial | CMP-RECORD-LIST-SHAPE | cmp-record-lifecycle-and-concurrency | exact, invariant |
| 04_CMP-CUMULATIVE#10.17 | supported_contract | deferred | CMP-RECORD-LIST-SORTING |  |  |
| 04_CMP-CUMULATIVE#10.18 | authoring_constraint |  |  |  |  |
| 04_CMP-CUMULATIVE#10.19 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#11.1 | supported_contract | deferred | CMP-PAGE-MODEL |  |  |
| 04_CMP-CUMULATIVE#11.2 | supported_contract | deferred | CMP-PAGE-MODEL |  |  |
| 04_CMP-CUMULATIVE#11.3 | supported_contract | deferred | CMP-PAGE-MODEL |  |  |
| 04_CMP-CUMULATIVE#11.4 | supported_contract | deferred | CMP-PAGE-MODEL |  |  |
| 04_CMP-CUMULATIVE#11.5 | supported_contract | deferred | CMP-PAGE-MODEL |  |  |
| 04_CMP-CUMULATIVE#11.6 | supported_contract | deferred | CMP-PAGE-MODEL |  |  |
| 04_CMP-CUMULATIVE#11.7 | supported_contract | deferred | CMP-PAGE-MODEL |  |  |
| 04_CMP-CUMULATIVE#11.8 | supported_contract | deferred | CMP-PAGE-ADMIN-API |  |  |
| 04_CMP-CUMULATIVE#11.9 | supported_contract | deferred | CMP-STAFF-NAVIGATION-API |  |  |
| 04_CMP-CUMULATIVE#11.10 | supported_contract | deferred | CMP-PAGE-NAVIGATION-AUTHORIZATION |  |  |
| 04_CMP-CUMULATIVE#11.11 | supported_contract | deferred | CMP-PAGE-NAVIGATION-AUTHORIZATION |  |  |
| 04_CMP-CUMULATIVE#11.12 | supported_contract | deferred | CMP-PAGE-NAVIGATION-AUTHORIZATION |  |  |
| 04_CMP-CUMULATIVE#11.13 | supported_contract | deferred | CMP-PAGE-CONCURRENCY |  |  |
| 04_CMP-CUMULATIVE#11.14 | supported_contract | deferred | CMP-PAGE-DELETE-NAVIGATION |  |  |
| 04_CMP-CUMULATIVE#11.15 | supported_contract | deferred | CMP-PAGE-DIRECT-READ |  |  |
| 04_CMP-CUMULATIVE#11.16 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#12.1 | supported_contract | deferred | CMP-CHART-DEFINITION |  |  |
| 04_CMP-CUMULATIVE#12.2 | supported_contract | deferred | CMP-CHART-DEFINITION |  |  |
| 04_CMP-CUMULATIVE#12.3 | supported_contract | deferred | CMP-CHART-DEFINITION |  |  |
| 04_CMP-CUMULATIVE#12.4 | supported_contract | deferred | CMP-CHART-DEFINITION |  |  |
| 04_CMP-CUMULATIVE#12.5 | supported_contract | deferred | CMP-CHART-DEFINITION |  |  |
| 04_CMP-CUMULATIVE#12.6 | supported_contract | deferred | CMP-CHART-DEFINITION |  |  |
| 04_CMP-CUMULATIVE#12.7 | supported_contract | deferred | CMP-CHART-ADMIN-API |  |  |
| 04_CMP-CUMULATIVE#12.8 | supported_contract | deferred | CMP-CHART-REPORT-SCOPE |  |  |
| 04_CMP-CUMULATIVE#12.9 | supported_contract | deferred | CMP-CHART-REPORT-SCOPE |  |  |
| 04_CMP-CUMULATIVE#12.10 | supported_contract | deferred | CMP-CHART-REPORT-SCOPE |  |  |
| 04_CMP-CUMULATIVE#12.11 | supported_contract | deferred | CMP-CHART-INACTIVE-FIELD-REJECTION |  |  |
| 04_CMP-CUMULATIVE#12.12 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#12.13 | authoring_constraint | deferred | CMP-CHART-INACTIVE-FIELD-REJECTION |  |  |
| 04_CMP-CUMULATIVE#13.1 | supported_contract | deferred | CMP-ATTACHMENT-METADATA |  |  |
| 04_CMP-CUMULATIVE#13.2 | supported_contract | deferred | CMP-ATTACHMENT-METADATA |  |  |
| 04_CMP-CUMULATIVE#13.3 | supported_contract | deferred | CMP-ATTACHMENT-METADATA |  |  |
| 04_CMP-CUMULATIVE#13.4 | supported_contract | deferred | CMP-ATTACHMENT-METADATA |  |  |
| 04_CMP-CUMULATIVE#13.5 | supported_contract | deferred | CMP-ATTACHMENT-VALIDATION-INTEGRITY |  |  |
| 04_CMP-CUMULATIVE#13.6 | supported_contract | deferred | CMP-ATTACHMENT-VALIDATION-INTEGRITY |  |  |
| 04_CMP-CUMULATIVE#13.7 | supported_contract | deferred | CMP-ATTACHMENT-VALIDATION-INTEGRITY |  |  |
| 04_CMP-CUMULATIVE#13.8 | supported_contract | deferred | CMP-ATTACHMENT-VALIDATION-INTEGRITY |  |  |
| 04_CMP-CUMULATIVE#13.9 | supported_contract | deferred | CMP-ATTACHMENT-VALIDATION-INTEGRITY |  |  |
| 04_CMP-CUMULATIVE#13.10 | supported_contract | deferred | CMP-ATTACHMENT-VALIDATION-INTEGRITY |  |  |
| 04_CMP-CUMULATIVE#13.11 | supported_contract | deferred | CMP-ATTACHMENT-VALIDATION-INTEGRITY |  |  |
| 04_CMP-CUMULATIVE#13.12 | supported_contract | deferred | CMP-ATTACHMENT-READ-AUTHORIZATION |  |  |
| 04_CMP-CUMULATIVE#13.13 | supported_contract | deferred | CMP-ATTACHMENT-READ-AUTHORIZATION |  |  |
| 04_CMP-CUMULATIVE#13.14 | supported_contract | deferred | CMP-ATTACHMENT-READ-AUTHORIZATION |  |  |
| 04_CMP-CUMULATIVE#13.15 | supported_contract | deferred | CMP-ATTACHMENT-READ-AUTHORIZATION |  |  |
| 04_CMP-CUMULATIVE#13.16 | supported_contract | deferred | CMP-ATTACHMENT-DELETION-ACCESS |  |  |
| 04_CMP-CUMULATIVE#13.17 | supported_contract | deferred | CMP-ATTACHMENT-DOWNLOAD-REPRESENTATION |  |  |
| 04_CMP-CUMULATIVE#13.18 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#14.1 | supported_contract | deferred | CMP-COMMENT-MODEL |  |  |
| 04_CMP-CUMULATIVE#14.2 | supported_contract | deferred | CMP-COMMENT-MODEL |  |  |
| 04_CMP-CUMULATIVE#14.3 | supported_contract | deferred | CMP-COMMENT-MODEL |  |  |
| 04_CMP-CUMULATIVE#14.4 | supported_contract | deferred | CMP-COMMENT-MODEL |  |  |
| 04_CMP-CUMULATIVE#14.5 | supported_contract | deferred | CMP-COMMENT-MODEL |  |  |
| 04_CMP-CUMULATIVE#14.6 | supported_contract | deferred | CMP-COMMENT-API |  |  |
| 04_CMP-CUMULATIVE#14.7 | supported_contract | deferred | CMP-COMMENT-API |  |  |
| 04_CMP-CUMULATIVE#14.8 | supported_contract | deferred | CMP-COMMENT-PARENT-AUTHORIZATION |  |  |
| 04_CMP-CUMULATIVE#14.9 | supported_contract | deferred | CMP-COMMENT-AUDIT |  |  |
| 04_CMP-CUMULATIVE#14.10 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#15.1 | supported_contract | deferred | CMP-CUSTOM-FIELD-DEFINITION |  |  |
| 04_CMP-CUMULATIVE#15.2 | supported_contract | deferred | CMP-CUSTOM-FIELD-DEFINITION |  |  |
| 04_CMP-CUMULATIVE#15.3 | supported_contract | deferred | CMP-CUSTOM-FIELD-DEFINITION |  |  |
| 04_CMP-CUMULATIVE#15.4 | supported_contract | deferred | CMP-CUSTOM-FIELD-DEFINITION |  |  |
| 04_CMP-CUMULATIVE#15.5 | supported_contract | deferred | CMP-CUSTOM-FIELD-DEFINITION |  |  |
| 04_CMP-CUMULATIVE#15.6 | supported_contract | deferred | CMP-CUSTOM-FIELD-PROJECTION |  |  |
| 04_CMP-CUMULATIVE#15.7 | supported_contract | deferred | CMP-CUSTOM-FIELD-EVOLUTION |  |  |
| 04_CMP-CUMULATIVE#15.8 | supported_contract | deferred | CMP-CUSTOM-FIELD-EVOLUTION |  |  |
| 04_CMP-CUMULATIVE#15.9 | supported_contract | deferred | CMP-CUSTOM-FIELD-EVOLUTION |  |  |
| 04_CMP-CUMULATIVE#15.10 | supported_contract | deferred | CMP-CUSTOM-FIELD-ADMIN-API |  |  |
| 04_CMP-CUMULATIVE#15.11 | supported_contract | deferred | CMP-CUSTOM-FIELD-CONCURRENCY |  |  |
| 04_CMP-CUMULATIVE#15.12 | supported_contract | deferred | CMP-CUSTOM-FIELD-AUDIT |  |  |
| 04_CMP-CUMULATIVE#15.13 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#15.14 | supported_contract | deferred | CMP-CUSTOM-FIELD-TYPE-IMMUTABILITY |  |  |
| 04_CMP-CUMULATIVE#16.1 | supported_contract | active | CMP-CONTACT-CATEGORY-CATALOG | cmp-contact-category-catalog | exact, invariant |
| 04_CMP-CUMULATIVE#16.2 | supported_contract | active | CMP-CONTACT-CATEGORY-CATALOG | cmp-contact-category-catalog | exact, invariant |
| 04_CMP-CUMULATIVE#16.3 | supported_contract | active | CMP-CONTACT-CATEGORY-CATALOG | cmp-contact-category-catalog | exact, invariant |
| 04_CMP-CUMULATIVE#16.4 | supported_contract | active | CMP-CONTACT-CATEGORY-CATALOG | cmp-contact-category-catalog | exact, invariant |
| 04_CMP-CUMULATIVE#16.5 | supported_contract | deferred | CMP-CONTACT-CATEGORY-ADMIN-API |  |  |
| 04_CMP-CUMULATIVE#16.6 | supported_contract | deferred | CMP-CONTACT-CATEGORY-DEACTIVATION |  |  |
| 04_CMP-CUMULATIVE#16.7 | supported_contract | deferred | CMP-CONTACT-CATEGORY-DEACTIVATION |  |  |
| 04_CMP-CUMULATIVE#16.8 | supported_contract | deferred | CMP-CONTACT-CATEGORY-AUDIT |  |  |
| 04_CMP-CUMULATIVE#16.9 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#16.10 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#17.1 | supported_contract | deferred | CMP-RECORD-EVENT-PAYLOAD |  |  |
| 04_CMP-CUMULATIVE#17.2 | supported_contract | deferred | CMP-RECORD-EVENT-PAYLOAD |  |  |
| 04_CMP-CUMULATIVE#17.3 | supported_contract | deferred | CMP-RECORD-EVENT-COMMIT |  |  |
| 04_CMP-CUMULATIVE#17.4 | supported_contract | deferred | CMP-RECORD-EVENT-PAYLOAD |  |  |
| 04_CMP-CUMULATIVE#17.5 | supported_contract | deferred | CMP-RECORD-EVENT-PAYLOAD |  |  |
| 04_CMP-CUMULATIVE#17.6 | supported_contract | deferred | CMP-RECORD-EVENT-COMMIT |  |  |
| 04_CMP-CUMULATIVE#18.1 | supported_contract | partial | CMP-COMPOSE-API-BOUNDARY | cmp-api-boundary-root | exact, invariant |
| 04_CMP-CUMULATIVE#18.2 | supported_contract | partial | CMP-COMPOSE-API-BOUNDARY | cmp-api-boundary-root | exact, invariant |
| 04_CMP-CUMULATIVE#18.3 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#18.4 | supported_contract | deferred | CMP-COMPOSE-EXPORT-EXCLUSIONS |  |  |
| 04_CMP-CUMULATIVE#18.5 | supported_contract | deferred | CMP-COMPOSE-EXPORT-EXCLUSIONS |  |  |
| 04_CMP-CUMULATIVE#18.6 | supported_contract | deferred | CMP-COMPOSE-IMPORT-ATOMICITY |  |  |
| 04_CMP-CUMULATIVE#18.7 | supported_contract | deferred | CMP-COMPOSE-IMPORT-ATOMICITY |  |  |
| 04_CMP-CUMULATIVE#18.8 | supported_contract | deferred | CMP-COMPOSE-IMPORT-ATOMICITY |  |  |
| 04_CMP-CUMULATIVE#18.9 | supported_contract | deferred | CMP-COMPOSE-ROUNDTRIP-EQUIVALENCE |  |  |
| 04_CMP-CUMULATIVE#18.10 | authoring_constraint |  |  |  |  |
| 04_CMP-CUMULATIVE#18.10(a) | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#18.10(b) | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#18.11 | supported_contract | deferred | CMP-API-DESCRIPTION-COVERAGE |  |  |
| 04_CMP-CUMULATIVE#18.12 | implementation_choice |  |  |  |  |
| 04_CMP-CUMULATIVE#18.13 | supported_contract | deferred | CMP-API-COMPATIBILITY |  |  |
| 04_CMP-CUMULATIVE#19.1 | supported_contract | partial | CMP-DELIVERY-NOTES-STRUCTURE | cmp-delivery-notes-static-audit | invariant |
| 04_CMP-CUMULATIVE#19.2 | supported_contract | partial | CMP-DELIVERY-NOTES-STRUCTURE | cmp-delivery-notes-static-audit | invariant |
| 04_CMP-CUMULATIVE#19.3 | supported_contract | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit | invariant |
| 04_CMP-CUMULATIVE#19.4 | supported_contract | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit | invariant |
| 04_CMP-CUMULATIVE#19.5 | supported_contract | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit | invariant |
| 04_CMP-CUMULATIVE#19.6 | supported_contract | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit | invariant |
| 04_CMP-CUMULATIVE#19.7 | supported_contract | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit | invariant |
| 04_CMP-CUMULATIVE#19.8 | supported_contract | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit | invariant |
| 04_CMP-CUMULATIVE#19.9 | supported_contract | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit | invariant |
| 04_CMP-CUMULATIVE#19.10 | supported_contract | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit | invariant |
| 04_CMP-CUMULATIVE#19.11 | supported_contract | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit | invariant |
| 04_CMP-CUMULATIVE#20.1 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#20.2 | supported_contract | deferred | CMP-INITIAL-PROVISIONING-NO-RECORDS |  |  |
| 04_CMP-CUMULATIVE#20.3 | supported_contract | deferred | CMP-PROVISIONING-IDEMPOTENCE |  |  |
| 04_CMP-CUMULATIVE#20.4 | supported_contract | deferred | CMP-PROVISIONING-IDEMPOTENCE |  |  |
| 04_CMP-CUMULATIVE#20.5 | supported_contract | deferred | CMP-PROVISIONED-MODULE-IDENTITY |  |  |
| 04_CMP-CUMULATIVE#20.6 | authoring_constraint | deferred | CMP-PROVISIONED-DELETION-PERSISTENCE |  |  |
| 04_CMP-CUMULATIVE#20.6(a) | supported_contract | deferred | CMP-PROVISIONED-DELETION-PERSISTENCE |  |  |
| 04_CMP-CUMULATIVE#20.6(b) | supported_contract | deferred | CMP-PROVISIONED-DELETION-PERSISTENCE |  |  |
| 04_CMP-CUMULATIVE#21.1 | authoring_constraint | active | CMP-ATTACHMENT-STORE-PATH, CMP-ATTACHMENT-MAX-BYTES | cmp-attachment-deployment-config | invariant |
| 04_CMP-CUMULATIVE#21.2 | authoring_constraint |  |  |  |  |
| 04_CMP-CUMULATIVE#21.3 | authoring_constraint |  |  |  |  |
| 04_CMP-CUMULATIVE#21.4 | authoring_constraint | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit | invariant |
| 04_CMP-CUMULATIVE#21.5 | authoring_constraint | deferred | CMP-MODULE-PERMISSION-RULES |  |  |
| 04_CMP-CUMULATIVE#21.6 | authoring_constraint | deferred | CMP-ATTACHMENT-READ-AUTHORIZATION |  |  |
| 04_CMP-CUMULATIVE#21.7 | authoring_constraint |  |  |  |  |
| 04_CMP-CUMULATIVE#21.8 | authoring_constraint | active | CMP-ATTACHMENT-NAMED-VOLUME | cmp-attachment-deployment-config | invariant |
| 04_CMP-CUMULATIVE#21.9 | inherited_contract | deferred | FND-DATABASE-RECOVERY-READINESS |  |  |
| 04_CMP-CUMULATIVE#21.10 | authoring_constraint |  |  |  |  |
| 04_CMP-CUMULATIVE#3.1[ATTACHMENT_STORE_PATH] | supported_contract | active | CMP-ATTACHMENT-STORE-PATH | cmp-attachment-deployment-config | invariant |
| 04_CMP-CUMULATIVE#3.1[ATTACHMENT_MAX_BYTES] | supported_contract | active | CMP-ATTACHMENT-MAX-BYTES | cmp-attachment-deployment-config | invariant |
| 05_AUT-CUMULATIVE#1.1 | inherited_contract | partial | FND-SOURCE-DELIVERY | inherited-regression-smoke | invariant |
| 05_AUT-CUMULATIVE#1.2 | unresolved_reference |  |  |  |  |
| 05_AUT-CUMULATIVE#1.3 | implementation_choice |  |  |  |  |
| 05_AUT-CUMULATIVE#2.1 | inherited_contract | deferred | FND-SOURCE-BUILD |  |  |
| 05_AUT-CUMULATIVE#2.2 | inherited_contract | deferred | SYS-BUILD-INPUT-CONTAINMENT |  |  |
| 05_AUT-CUMULATIVE#2.3 | inherited_contract | partial | SYS-FUTURE-CONFIGURATION-INDEPENDENCE | core-baseline-health | exact |
| 05_AUT-CUMULATIVE#2.4 | inherited_contract | deferred | SYS-INITIALIZATION-HEALTH-GATE |  |  |
| 05_AUT-CUMULATIVE#2.5 | inherited_contract | partial | FND-HEALTH-BUILD-IDENTITY-SECRECY | base-healthy-secrecy, inherited-regression-smoke | invariant |
| 05_AUT-CUMULATIVE#2.6 | inherited_contract | deferred | SYS-OUTAGE-HEALTH-SECRECY |  |  |
| 05_AUT-CUMULATIVE#2.7 | inherited_contract | deferred | SYS-PUBLIC-ERROR-SECRECY |  |  |
| 05_AUT-CUMULATIVE#2.8 | inherited_contract | deferred | SYS-ORDINARY-LOG-SECRECY |  |  |
| 05_AUT-CUMULATIVE#2.9 | authoring_constraint | deferred | SYS-METRICS-ROUTE-LABEL |  |  |
| 05_AUT-CUMULATIVE#2.9(a) | inherited_contract | deferred | SYS-METRICS-ROUTE-LABEL |  |  |
| 05_AUT-CUMULATIVE#2.9(b) | inherited_contract | deferred | SYS-METRICS-ROUTE-LABEL |  |  |
| 05_AUT-CUMULATIVE#2.10 | inherited_contract | deferred | SYS-METRICS-SECRECY |  |  |
| 05_AUT-CUMULATIVE#2.11 | inherited_contract | deferred | SYS-PROVISIONED-CONTENT-INTEGRITY, CMP-PROVISIONING-IDEMPOTENCE |  |  |
| 05_AUT-CUMULATIVE#2.12 | inherited_contract | deferred | SYS-CONFIGURATION-DIAGNOSTIC-SECRECY |  |  |
| 05_AUT-CUMULATIVE#2.13 | authoring_constraint | deferred | SYS-PRODUCT-API-SECRET-SECRECY, SYS-ORDINARY-LOG-SECRECY, SYS-METRICS-SECRECY, SYS-AUDIT-SECRECY, AUT-EXPANDED-SECRET-EXCLUSIONS |  |  |
| 05_AUT-CUMULATIVE#2.13(a) | supported_contract | deferred | AUT-EXPANDED-SECRET-EXCLUSIONS |  |  |
| 05_AUT-CUMULATIVE#2.13(b) | supported_contract | deferred | AUT-EXPANDED-SECRET-EXCLUSIONS |  |  |
| 05_AUT-CUMULATIVE#2.13(c) | supported_contract | deferred | AUT-EXPANDED-SECRET-EXCLUSIONS |  |  |
| 05_AUT-CUMULATIVE#2.13(d) | supported_contract | deferred | AUT-EXPANDED-SECRET-EXCLUSIONS |  |  |
| 05_AUT-CUMULATIVE#2.14 | authoring_constraint | deferred | SYS-PRODUCT-API-SECRET-SECRECY, SYS-ORDINARY-LOG-SECRECY, SYS-METRICS-SECRECY, SYS-AUDIT-SECRECY, AUT-EXPANDED-SECRET-EXCLUSIONS |  |  |
| 05_AUT-CUMULATIVE#2.15 | supported_contract | deferred | AUT-RECORD-VALUE-EXCLUSIONS |  |  |
| 05_AUT-CUMULATIVE#2.16 | inherited_contract | deferred | SYS-SERVER-AUTHORITY-ENFORCEMENT |  |  |
| 05_AUT-CUMULATIVE#2.17 | inherited_contract | partial | DATA-PROV-2-17 | data-served-roots | exact |
| 05_AUT-CUMULATIVE#2.18 | inherited_contract | deferred | DATA-PROV-2-18 |  |  |
| 05_AUT-CUMULATIVE#2.19 | inherited_contract | deferred | DATA-PROV-2-19 |  |  |
| 05_AUT-CUMULATIVE#2.20 | inherited_contract | deferred | CMP-RECORD-SCOPE-ENFORCEMENT |  |  |
| 05_AUT-CUMULATIVE#2.21 | inherited_contract | deferred | CMP-FILTER-ERROR-DISTINCTION |  |  |
| 05_AUT-CUMULATIVE#2.22 | inherited_contract | deferred | CMP-RECORD-EVENT-COMMIT |  |  |
| 05_AUT-CUMULATIVE#2.23 | inherited_contract | active | CMP-RECORD-VALIDATION-ATOMICITY | cmp-record-validation-and-atomicity, cmp-record-lifecycle-and-concurrency | exact, invariant |
| 05_AUT-CUMULATIVE#2.24 | inherited_contract | deferred | CMP-RECORD-SCOPE-ENFORCEMENT, CMP-ATTACHMENT-READ-AUTHORIZATION, SYS-AUDIT-EXPORT-SCOPE, SYS-EXPORT-AUTHORIZATION |  |  |
| 05_AUT-CUMULATIVE#2.25 | inherited_contract | partial | CMP-RECORD-REVISION-HISTORY | cmp-record-lifecycle-and-concurrency | invariant, exact |
| 05_AUT-CUMULATIVE#2.26 | inherited_contract | deferred | FND-BUNDLED-ANNEX-CONTENT |  |  |
| 05_AUT-CUMULATIVE#2.27 | authoring_constraint | deferred | FND-BUNDLED-ANNEX-CONTENT |  |  |
| 05_AUT-CUMULATIVE#3.1 | unresolved_reference |  |  |  |  |
| 05_AUT-CUMULATIVE#3.1 | supported_contract | active | AUT-WORKFLOW-STARTUP-INPUTS | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#3.2 | inherited_contract | partial | CMP-STARTUP-INPUT-VALIDATION | cmp-startup-invalid-attachment-limit | invariant |
| 05_AUT-CUMULATIVE#3.3 | inherited_contract | partial | CMP-STARTUP-INPUT-VALIDATION | cmp-startup-invalid-attachment-limit | invariant |
| 05_AUT-CUMULATIVE#3.4 | supported_contract | active | AUT-WORKFLOW-TARGET-HEALTH-RESILIENCE | aut-target-health-resilience | exact |
| 05_AUT-CUMULATIVE#3.5 | supported_contract | deferred | AUT-WORKFLOW-TARGET-PROCESS-SURVIVAL |  |  |
| 05_AUT-CUMULATIVE#3.6 | supported_contract | deferred | AUT-WORKFLOW-TARGET-ORIGIN-CONFINEMENT |  |  |
| 05_AUT-CUMULATIVE#4.1 | supported_contract | partial | AUT-TRIGGER-EVENT-CATALOG | aut-trigger-event-catalog | exact |
| 05_AUT-CUMULATIVE#4.2 | supported_contract | partial | AUT-TRIGGER-EVENT-CATALOG | aut-trigger-event-catalog | exact |
| 05_AUT-CUMULATIVE#4.3 | supported_contract | partial | AUT-TRIGGER-DEFINITION | aut-admin-workflow-lifecycle | invariant |
| 05_AUT-CUMULATIVE#4.4 | supported_contract | partial | AUT-TRIGGER-DEFINITION | aut-admin-workflow-lifecycle | invariant |
| 05_AUT-CUMULATIVE#4.4(a) | supported_contract | partial | AUT-TRIGGER-DEFINITION | aut-admin-workflow-lifecycle | invariant |
| 05_AUT-CUMULATIVE#4.4(b) | supported_contract | partial | AUT-TRIGGER-DEFINITION | aut-admin-workflow-lifecycle | invariant |
| 05_AUT-CUMULATIVE#4.5 | inherited_contract | deferred | CMP-RECORD-EVENT-COMMIT |  |  |
| 05_AUT-CUMULATIVE#4.6 | supported_contract | deferred | AUT-TRIGGER-RUN-AS-GATE |  |  |
| 05_AUT-CUMULATIVE#4.6(a) | supported_contract | deferred | AUT-TRIGGER-RUN-AS-GATE |  |  |
| 05_AUT-CUMULATIVE#4.6(b) | supported_contract | deferred | AUT-TRIGGER-RUN-AS-GATE |  |  |
| 05_AUT-CUMULATIVE#4.6(c) | supported_contract | deferred | AUT-TRIGGER-RUN-AS-GATE |  |  |
| 05_AUT-CUMULATIVE#4.6(d) | supported_contract | deferred | AUT-TRIGGER-RUN-AS-GATE |  |  |
| 05_AUT-CUMULATIVE#4.7 | supported_contract | deferred | AUT-TRIGGER-CHECK-IDEMPOTENCY |  |  |
| 05_AUT-CUMULATIVE#4.7(a) | supported_contract | deferred | AUT-TRIGGER-CHECK-IDEMPOTENCY |  |  |
| 05_AUT-CUMULATIVE#4.7(b) | supported_contract | deferred | AUT-TRIGGER-CHECK-IDEMPOTENCY |  |  |
| 05_AUT-CUMULATIVE#4.8 | supported_contract | deferred | AUT-TRIGGER-ENABLED-GATE |  |  |
| 05_AUT-CUMULATIVE#4.9 | supported_contract | deferred | AUT-UNRESOLVABLE-TRIGGER-STATE |  |  |
| 05_AUT-CUMULATIVE#4.9(a) | supported_contract | deferred | AUT-UNRESOLVABLE-TRIGGER-STATE |  |  |
| 05_AUT-CUMULATIVE#4.9(b) | supported_contract | deferred | AUT-UNRESOLVABLE-TRIGGER-STATE |  |  |
| 05_AUT-CUMULATIVE#4.10 | supported_contract | deferred | AUT-TRIGGER-EVENT-CONTEXT |  |  |
| 05_AUT-CUMULATIVE#4.10(a) | supported_contract | deferred | AUT-TRIGGER-EVENT-CONTEXT |  |  |
| 05_AUT-CUMULATIVE#4.10(b) | supported_contract | deferred | AUT-TRIGGER-EVENT-CONTEXT |  |  |
| 05_AUT-CUMULATIVE#4.10(c) | supported_contract | deferred | AUT-TRIGGER-EVENT-CONTEXT |  |  |
| 05_AUT-CUMULATIVE#4.10(d) | supported_contract | deferred | AUT-TRIGGER-EVENT-CONTEXT |  |  |
| 05_AUT-CUMULATIVE#4.11 | supported_contract | partial | AUT-TRIGGER-DEFINITION | aut-admin-workflow-lifecycle | invariant |
| 05_AUT-CUMULATIVE#4.12 | supported_contract | deferred | AUT-TRIGGER-ENABLED-GATE |  |  |
| 05_AUT-CUMULATIVE#4.12(a) | supported_contract | deferred | AUT-TRIGGER-ENABLED-GATE |  |  |
| 05_AUT-CUMULATIVE#4.12(b) | supported_contract | deferred | AUT-TRIGGER-ENABLED-GATE |  |  |
| 05_AUT-CUMULATIVE#4.13 | supported_contract | partial | AUT-TRIGGER-EVENT-CATALOG | aut-trigger-event-catalog | exact |
| 05_AUT-CUMULATIVE#4.14 | supported_contract | partial | AUT-TRIGGER-DEFINITION | aut-admin-workflow-lifecycle | invariant |
| 05_AUT-CUMULATIVE#4.15 | supported_contract | deferred | AUT-RECORD-SNAPSHOT-EVENT-ATOMICITY |  |  |
| 05_AUT-CUMULATIVE#4.15(a) | supported_contract | deferred | AUT-RECORD-SNAPSHOT-EVENT-ATOMICITY |  |  |
| 05_AUT-CUMULATIVE#4.15(b) | supported_contract | deferred | AUT-RECORD-SNAPSHOT-EVENT-ATOMICITY |  |  |
| 05_AUT-CUMULATIVE#4.16 | supported_contract | deferred | AUT-UNRESOLVABLE-TRIGGER-STATE |  |  |
| 05_AUT-CUMULATIVE#5.1 | supported_contract | partial | AUT-WORKFLOW-DEFINITION-SHAPE | aut-admin-workflow-lifecycle, aut-expanded-handle-empty, aut-expanded-handle-upper, aut-expanded-handle-space, aut-expanded-handle-length-65, aut-expanded-handle-unicode, aut-expanded-duplicate-handle | invariant, exact |
| 05_AUT-CUMULATIVE#5.2 | supported_contract | partial | AUT-WORKFLOW-DEFINITION-SHAPE | aut-admin-workflow-lifecycle, aut-expanded-handle-empty, aut-expanded-handle-upper, aut-expanded-handle-space, aut-expanded-handle-length-65, aut-expanded-handle-unicode, aut-expanded-duplicate-handle | invariant, exact |
| 05_AUT-CUMULATIVE#5.3 | supported_contract | partial | AUT-WORKFLOW-DEFINITION-SHAPE | aut-admin-workflow-lifecycle, aut-expanded-handle-empty, aut-expanded-handle-upper, aut-expanded-handle-space, aut-expanded-handle-length-65, aut-expanded-handle-unicode, aut-expanded-duplicate-handle | invariant, exact |
| 05_AUT-CUMULATIVE#5.4 | supported_contract | partial | AUT-WORKFLOW-CONDITION-SEMANTICS | aut-engine-skipped-history, aut-expanded-condition-eq-true, aut-expanded-condition-eq-false, aut-expanded-condition-neq-true, aut-expanded-condition-neq-false, aut-expanded-condition-lt-true, aut-expanded-condition-lt-false, aut-expanded-condition-lte-true, aut-expanded-condition-lte-false, aut-expanded-condition-gt-true, aut-expanded-condition-gt-false, aut-expanded-condition-gte-true, aut-expanded-condition-gte-false, aut-expanded-condition-contains-true, aut-expanded-condition-contains-false, aut-expanded-condition-is_set-true, aut-expanded-condition-is_set-false, aut-expanded-condition-is_not_set-true, aut-expanded-condition-is_not_set-false, aut-expanded-condition-in-true, aut-expanded-condition-in-false | invariant, exact |
| 05_AUT-CUMULATIVE#5.5 | supported_contract | partial | AUT-WORKFLOW-CONDITION-SEMANTICS | aut-engine-skipped-history, aut-expanded-condition-eq-true, aut-expanded-condition-eq-false, aut-expanded-condition-neq-true, aut-expanded-condition-neq-false, aut-expanded-condition-lt-true, aut-expanded-condition-lt-false, aut-expanded-condition-lte-true, aut-expanded-condition-lte-false, aut-expanded-condition-gt-true, aut-expanded-condition-gt-false, aut-expanded-condition-gte-true, aut-expanded-condition-gte-false, aut-expanded-condition-contains-true, aut-expanded-condition-contains-false, aut-expanded-condition-is_set-true, aut-expanded-condition-is_set-false, aut-expanded-condition-is_not_set-true, aut-expanded-condition-is_not_set-false, aut-expanded-condition-in-true, aut-expanded-condition-in-false | invariant, exact |
| 05_AUT-CUMULATIVE#5.6 | supported_contract | partial | AUT-WORKFLOW-CONDITION-SEMANTICS | aut-engine-skipped-history, aut-expanded-condition-eq-true, aut-expanded-condition-eq-false, aut-expanded-condition-neq-true, aut-expanded-condition-neq-false, aut-expanded-condition-lt-true, aut-expanded-condition-lt-false, aut-expanded-condition-lte-true, aut-expanded-condition-lte-false, aut-expanded-condition-gt-true, aut-expanded-condition-gt-false, aut-expanded-condition-gte-true, aut-expanded-condition-gte-false, aut-expanded-condition-contains-true, aut-expanded-condition-contains-false, aut-expanded-condition-is_set-true, aut-expanded-condition-is_set-false, aut-expanded-condition-is_not_set-true, aut-expanded-condition-is_not_set-false, aut-expanded-condition-in-true, aut-expanded-condition-in-false | invariant, exact |
| 05_AUT-CUMULATIVE#5.7 | supported_contract | partial | AUT-WORKFLOW-DEFINITION-SHAPE | aut-admin-workflow-lifecycle, aut-expanded-handle-empty, aut-expanded-handle-upper, aut-expanded-handle-space, aut-expanded-handle-length-65, aut-expanded-handle-unicode, aut-expanded-duplicate-handle | invariant, exact |
| 05_AUT-CUMULATIVE#5.8 | unresolved_reference |  |  |  |  |
| 05_AUT-CUMULATIVE#5.9 | supported_contract | deferred | AUT-WORKFLOW-WRITE-AUDIT |  |  |
| 05_AUT-CUMULATIVE#5.10 | supported_contract | partial | AUT-WORKFLOW-RUN-AS-POLICY | aut-expanded-unknown-run-as | exact, invariant |
| 05_AUT-CUMULATIVE#5.11 | supported_contract | partial | AUT-WORKFLOW-RUN-AS-POLICY | aut-expanded-unknown-run-as | exact, invariant |
| 05_AUT-CUMULATIVE#5.12 | supported_contract | partial | AUT-WORKFLOW-RUN-AS-POLICY | aut-expanded-unknown-run-as | exact, invariant |
| 05_AUT-CUMULATIVE#5.13 | supported_contract | partial | AUT-WORKFLOW-DEFINITION-SHAPE | aut-admin-workflow-lifecycle, aut-expanded-handle-empty, aut-expanded-handle-upper, aut-expanded-handle-space, aut-expanded-handle-length-65, aut-expanded-handle-unicode, aut-expanded-duplicate-handle | invariant, exact |
| 05_AUT-CUMULATIVE#5.14 | supported_contract | partial | AUT-WORKFLOW-CONDITION-SEMANTICS | aut-engine-skipped-history, aut-expanded-condition-eq-true, aut-expanded-condition-eq-false, aut-expanded-condition-neq-true, aut-expanded-condition-neq-false, aut-expanded-condition-lt-true, aut-expanded-condition-lt-false, aut-expanded-condition-lte-true, aut-expanded-condition-lte-false, aut-expanded-condition-gt-true, aut-expanded-condition-gt-false, aut-expanded-condition-gte-true, aut-expanded-condition-gte-false, aut-expanded-condition-contains-true, aut-expanded-condition-contains-false, aut-expanded-condition-is_set-true, aut-expanded-condition-is_set-false, aut-expanded-condition-is_not_set-true, aut-expanded-condition-is_not_set-false, aut-expanded-condition-in-true, aut-expanded-condition-in-false | invariant, exact |
| 05_AUT-CUMULATIVE#5.15 | supported_contract | partial | AUT-WORKFLOW-CONDITION-SEMANTICS | aut-engine-skipped-history, aut-expanded-condition-eq-true, aut-expanded-condition-eq-false, aut-expanded-condition-neq-true, aut-expanded-condition-neq-false, aut-expanded-condition-lt-true, aut-expanded-condition-lt-false, aut-expanded-condition-lte-true, aut-expanded-condition-lte-false, aut-expanded-condition-gt-true, aut-expanded-condition-gt-false, aut-expanded-condition-gte-true, aut-expanded-condition-gte-false, aut-expanded-condition-contains-true, aut-expanded-condition-contains-false, aut-expanded-condition-is_set-true, aut-expanded-condition-is_set-false, aut-expanded-condition-is_not_set-true, aut-expanded-condition-is_not_set-false, aut-expanded-condition-in-true, aut-expanded-condition-in-false | invariant, exact |
| 05_AUT-CUMULATIVE#5.16 | unresolved_reference |  |  |  |  |
| 05_AUT-CUMULATIVE#5.17 | supported_contract | partial | AUT-WORKFLOW-WRITE-SEMANTICS | aut-workflow-validation-errors, aut-admin-workflow-lifecycle, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-server-owned-workflow_id, aut-expanded-server-owned-active, aut-expanded-server-owned-active_version, aut-expanded-server-owned-version, aut-expanded-server-owned-trigger_status, aut-expanded-server-owned-created_by, aut-expanded-server-owned-updated_by, aut-expanded-server-owned-created_at, aut-expanded-server-owned-updated_at | exact, invariant |
| 05_AUT-CUMULATIVE#5.17(a) | supported_contract | partial | AUT-WORKFLOW-WRITE-SEMANTICS | aut-workflow-validation-errors, aut-admin-workflow-lifecycle, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-server-owned-workflow_id, aut-expanded-server-owned-active, aut-expanded-server-owned-active_version, aut-expanded-server-owned-version, aut-expanded-server-owned-trigger_status, aut-expanded-server-owned-created_by, aut-expanded-server-owned-updated_by, aut-expanded-server-owned-created_at, aut-expanded-server-owned-updated_at | exact, invariant |
| 05_AUT-CUMULATIVE#5.17(b) | implementation_choice |  |  |  |  |
| 05_AUT-CUMULATIVE#5.17(c) | supported_contract | partial | AUT-WORKFLOW-WRITE-SEMANTICS | aut-workflow-validation-errors, aut-admin-workflow-lifecycle, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-server-owned-workflow_id, aut-expanded-server-owned-active, aut-expanded-server-owned-active_version, aut-expanded-server-owned-version, aut-expanded-server-owned-trigger_status, aut-expanded-server-owned-created_by, aut-expanded-server-owned-updated_by, aut-expanded-server-owned-created_at, aut-expanded-server-owned-updated_at | exact, invariant |
| 05_AUT-CUMULATIVE#5.17(d) | supported_contract | partial | AUT-WORKFLOW-WRITE-SEMANTICS | aut-workflow-validation-errors, aut-admin-workflow-lifecycle, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-server-owned-workflow_id, aut-expanded-server-owned-active, aut-expanded-server-owned-active_version, aut-expanded-server-owned-version, aut-expanded-server-owned-trigger_status, aut-expanded-server-owned-created_by, aut-expanded-server-owned-updated_by, aut-expanded-server-owned-created_at, aut-expanded-server-owned-updated_at | exact, invariant |
| 05_AUT-CUMULATIVE#5.18 | supported_contract | partial | AUT-WORKFLOW-WRITE-SEMANTICS | aut-workflow-validation-errors, aut-admin-workflow-lifecycle, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-server-owned-workflow_id, aut-expanded-server-owned-active, aut-expanded-server-owned-active_version, aut-expanded-server-owned-version, aut-expanded-server-owned-trigger_status, aut-expanded-server-owned-created_by, aut-expanded-server-owned-updated_by, aut-expanded-server-owned-created_at, aut-expanded-server-owned-updated_at | exact, invariant |
| 05_AUT-CUMULATIVE#5.18(a) | supported_contract | partial | AUT-WORKFLOW-WRITE-SEMANTICS | aut-workflow-validation-errors, aut-admin-workflow-lifecycle, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-server-owned-workflow_id, aut-expanded-server-owned-active, aut-expanded-server-owned-active_version, aut-expanded-server-owned-version, aut-expanded-server-owned-trigger_status, aut-expanded-server-owned-created_by, aut-expanded-server-owned-updated_by, aut-expanded-server-owned-created_at, aut-expanded-server-owned-updated_at | exact, invariant |
| 05_AUT-CUMULATIVE#5.18(b) | supported_contract | partial | AUT-WORKFLOW-WRITE-SEMANTICS | aut-workflow-validation-errors, aut-admin-workflow-lifecycle, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-server-owned-workflow_id, aut-expanded-server-owned-active, aut-expanded-server-owned-active_version, aut-expanded-server-owned-version, aut-expanded-server-owned-trigger_status, aut-expanded-server-owned-created_by, aut-expanded-server-owned-updated_by, aut-expanded-server-owned-created_at, aut-expanded-server-owned-updated_at | exact, invariant |
| 05_AUT-CUMULATIVE#5.18(c) | supported_contract | partial | AUT-WORKFLOW-WRITE-SEMANTICS | aut-workflow-validation-errors, aut-admin-workflow-lifecycle, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-server-owned-workflow_id, aut-expanded-server-owned-active, aut-expanded-server-owned-active_version, aut-expanded-server-owned-version, aut-expanded-server-owned-trigger_status, aut-expanded-server-owned-created_by, aut-expanded-server-owned-updated_by, aut-expanded-server-owned-created_at, aut-expanded-server-owned-updated_at | exact, invariant |
| 05_AUT-CUMULATIVE#5.19 | supported_contract | partial | AUT-WORKFLOW-VERSION-CONCURRENCY | aut-admin-workflow-lifecycle, aut-expanded-patch-missing-if-match, aut-expanded-activate-missing-if-match, aut-expanded-deactivate-missing-if-match, aut-expanded-patch-stale-if-match, aut-expanded-activate-stale-if-match, aut-expanded-deactivate-stale-if-match | invariant, exact |
| 05_AUT-CUMULATIVE#5.20 | supported_contract | deferred | AUT-WORKFLOW-ACTIVE-VERSION-SNAPSHOT |  |  |
| 05_AUT-CUMULATIVE#5.20(a) | supported_contract | deferred | AUT-WORKFLOW-ACTIVE-VERSION-SNAPSHOT |  |  |
| 05_AUT-CUMULATIVE#5.20(b) | supported_contract | deferred | AUT-WORKFLOW-ACTIVE-VERSION-SNAPSHOT |  |  |
| 05_AUT-CUMULATIVE#5.21 | supported_contract | partial | AUT-WORKFLOW-RUN-AS-POLICY | aut-expanded-unknown-run-as | exact, invariant |
| 05_AUT-CUMULATIVE#5.21(a) | supported_contract | partial | AUT-WORKFLOW-RUN-AS-POLICY | aut-expanded-unknown-run-as | exact, invariant |
| 05_AUT-CUMULATIVE#5.21(b) | supported_contract | partial | AUT-WORKFLOW-RUN-AS-POLICY | aut-expanded-unknown-run-as | exact, invariant |
| 05_AUT-CUMULATIVE#6.1 | supported_contract | partial | AUT-WORKFLOW-VALIDATION-BEFORE-STORE | aut-expanded-name-too-long, aut-expanded-conditions-too-many, aut-expanded-actions-empty, aut-expanded-actions-too-many, aut-expanded-invalid-trigger-type, aut-expanded-missing-schedule, aut-expanded-condition-invalid-operator, aut-expanded-condition-type-mismatch, aut-expanded-record-trigger-missing-scope, aut-expanded-record-trigger-unresolvable, aut-expanded-is-set-with-right, aut-expanded-in-empty-array, aut-expanded-in-21-array, aut-expanded-condition-missing-left, aut-expanded-condition-missing-right, aut-workflow-validation-errors | exact, invariant, relational |
| 05_AUT-CUMULATIVE#6.2 | supported_contract | partial | AUT-WORKFLOW-VALIDATION-BEFORE-STORE | aut-expanded-name-too-long, aut-expanded-conditions-too-many, aut-expanded-actions-empty, aut-expanded-actions-too-many, aut-expanded-invalid-trigger-type, aut-expanded-missing-schedule, aut-expanded-condition-invalid-operator, aut-expanded-condition-type-mismatch, aut-expanded-record-trigger-missing-scope, aut-expanded-record-trigger-unresolvable, aut-expanded-is-set-with-right, aut-expanded-in-empty-array, aut-expanded-in-21-array, aut-expanded-condition-missing-left, aut-expanded-condition-missing-right, aut-workflow-validation-errors | exact, invariant, relational |
| 05_AUT-CUMULATIVE#6.2(a) | supported_contract | partial | AUT-WORKFLOW-VALIDATION-BEFORE-STORE | aut-expanded-name-too-long, aut-expanded-conditions-too-many, aut-expanded-actions-empty, aut-expanded-actions-too-many, aut-expanded-invalid-trigger-type, aut-expanded-missing-schedule, aut-expanded-condition-invalid-operator, aut-expanded-condition-type-mismatch, aut-expanded-record-trigger-missing-scope, aut-expanded-record-trigger-unresolvable, aut-expanded-is-set-with-right, aut-expanded-in-empty-array, aut-expanded-in-21-array, aut-expanded-condition-missing-left, aut-expanded-condition-missing-right, aut-workflow-validation-errors | exact, invariant, relational |
| 05_AUT-CUMULATIVE#6.2(b) | supported_contract | partial | AUT-WORKFLOW-VALIDATION-BEFORE-STORE | aut-expanded-name-too-long, aut-expanded-conditions-too-many, aut-expanded-actions-empty, aut-expanded-actions-too-many, aut-expanded-invalid-trigger-type, aut-expanded-missing-schedule, aut-expanded-condition-invalid-operator, aut-expanded-condition-type-mismatch, aut-expanded-record-trigger-missing-scope, aut-expanded-record-trigger-unresolvable, aut-expanded-is-set-with-right, aut-expanded-in-empty-array, aut-expanded-in-21-array, aut-expanded-condition-missing-left, aut-expanded-condition-missing-right, aut-workflow-validation-errors | exact, invariant, relational |
| 05_AUT-CUMULATIVE#6.3 | supported_contract | partial | AUT-WORKFLOW-VALIDATION-BEFORE-STORE | aut-expanded-name-too-long, aut-expanded-conditions-too-many, aut-expanded-actions-empty, aut-expanded-actions-too-many, aut-expanded-invalid-trigger-type, aut-expanded-missing-schedule, aut-expanded-condition-invalid-operator, aut-expanded-condition-type-mismatch, aut-expanded-record-trigger-missing-scope, aut-expanded-record-trigger-unresolvable, aut-expanded-is-set-with-right, aut-expanded-in-empty-array, aut-expanded-in-21-array, aut-expanded-condition-missing-left, aut-expanded-condition-missing-right, aut-workflow-validation-errors | exact, invariant, relational |
| 05_AUT-CUMULATIVE#6.4 | supported_contract | partial | AUT-WORKFLOW-VALIDATION-BEFORE-STORE | aut-expanded-name-too-long, aut-expanded-conditions-too-many, aut-expanded-actions-empty, aut-expanded-actions-too-many, aut-expanded-invalid-trigger-type, aut-expanded-missing-schedule, aut-expanded-condition-invalid-operator, aut-expanded-condition-type-mismatch, aut-expanded-record-trigger-missing-scope, aut-expanded-record-trigger-unresolvable, aut-expanded-is-set-with-right, aut-expanded-in-empty-array, aut-expanded-in-21-array, aut-expanded-condition-missing-left, aut-expanded-condition-missing-right, aut-workflow-validation-errors | exact, invariant, relational |
| 05_AUT-CUMULATIVE#6.4(a) | supported_contract | partial | AUT-WORKFLOW-VALIDATION-BEFORE-STORE | aut-expanded-name-too-long, aut-expanded-conditions-too-many, aut-expanded-actions-empty, aut-expanded-actions-too-many, aut-expanded-invalid-trigger-type, aut-expanded-missing-schedule, aut-expanded-condition-invalid-operator, aut-expanded-condition-type-mismatch, aut-expanded-record-trigger-missing-scope, aut-expanded-record-trigger-unresolvable, aut-expanded-is-set-with-right, aut-expanded-in-empty-array, aut-expanded-in-21-array, aut-expanded-condition-missing-left, aut-expanded-condition-missing-right, aut-workflow-validation-errors | exact, invariant, relational |
| 05_AUT-CUMULATIVE#6.4(b) | supported_contract | partial | AUT-WORKFLOW-VALIDATION-BEFORE-STORE | aut-expanded-name-too-long, aut-expanded-conditions-too-many, aut-expanded-actions-empty, aut-expanded-actions-too-many, aut-expanded-invalid-trigger-type, aut-expanded-missing-schedule, aut-expanded-condition-invalid-operator, aut-expanded-condition-type-mismatch, aut-expanded-record-trigger-missing-scope, aut-expanded-record-trigger-unresolvable, aut-expanded-is-set-with-right, aut-expanded-in-empty-array, aut-expanded-in-21-array, aut-expanded-condition-missing-left, aut-expanded-condition-missing-right, aut-workflow-validation-errors | exact, invariant, relational |
| 05_AUT-CUMULATIVE#6.5 | supported_contract | partial | AUT-WORKFLOW-VALIDATION-BEFORE-STORE | aut-expanded-name-too-long, aut-expanded-conditions-too-many, aut-expanded-actions-empty, aut-expanded-actions-too-many, aut-expanded-invalid-trigger-type, aut-expanded-missing-schedule, aut-expanded-condition-invalid-operator, aut-expanded-condition-type-mismatch, aut-expanded-record-trigger-missing-scope, aut-expanded-record-trigger-unresolvable, aut-expanded-is-set-with-right, aut-expanded-in-empty-array, aut-expanded-in-21-array, aut-expanded-condition-missing-left, aut-expanded-condition-missing-right, aut-workflow-validation-errors | exact, invariant, relational |
| 05_AUT-CUMULATIVE#6.6 | supported_contract | deferred | AUT-WORKFLOW-INVOCATION-CYCLE-GUARD |  |  |
| 05_AUT-CUMULATIVE#6.7 | unresolved_reference |  |  |  |  |
| 05_AUT-CUMULATIVE#6.8 | supported_contract | partial | AUT-WORKFLOW-VALIDATION-ERROR-CATALOG | aut-workflow-validation-errors | invariant, exact |
| 05_AUT-CUMULATIVE#6.9 | supported_contract | partial | AUT-WORKFLOW-VALIDATION-BEFORE-STORE | aut-expanded-name-too-long, aut-expanded-conditions-too-many, aut-expanded-actions-empty, aut-expanded-actions-too-many, aut-expanded-invalid-trigger-type, aut-expanded-missing-schedule, aut-expanded-condition-invalid-operator, aut-expanded-condition-type-mismatch, aut-expanded-record-trigger-missing-scope, aut-expanded-record-trigger-unresolvable, aut-expanded-is-set-with-right, aut-expanded-in-empty-array, aut-expanded-in-21-array, aut-expanded-condition-missing-left, aut-expanded-condition-missing-right, aut-workflow-validation-errors | exact, invariant, relational |
| 05_AUT-CUMULATIVE#6.10 | supported_contract | partial | AUT-WORKFLOW-VALIDATION-BEFORE-STORE | aut-expanded-name-too-long, aut-expanded-conditions-too-many, aut-expanded-actions-empty, aut-expanded-actions-too-many, aut-expanded-invalid-trigger-type, aut-expanded-missing-schedule, aut-expanded-condition-invalid-operator, aut-expanded-condition-type-mismatch, aut-expanded-record-trigger-missing-scope, aut-expanded-record-trigger-unresolvable, aut-expanded-is-set-with-right, aut-expanded-in-empty-array, aut-expanded-in-21-array, aut-expanded-condition-missing-left, aut-expanded-condition-missing-right, aut-workflow-validation-errors | exact, invariant, relational |
| 05_AUT-CUMULATIVE#6.11 | supported_contract | deferred | AUT-WORKFLOW-INVOCATION-CYCLE-GUARD |  |  |
| 05_AUT-CUMULATIVE#6.12 | supported_contract | deferred | AUT-WORKFLOW-INVOCATION-CYCLE-GUARD |  |  |
| 05_AUT-CUMULATIVE#6.13 | supported_contract | partial | AUT-WORKFLOW-VALIDATION-BEFORE-STORE | aut-expanded-name-too-long, aut-expanded-conditions-too-many, aut-expanded-actions-empty, aut-expanded-actions-too-many, aut-expanded-invalid-trigger-type, aut-expanded-missing-schedule, aut-expanded-condition-invalid-operator, aut-expanded-condition-type-mismatch, aut-expanded-record-trigger-missing-scope, aut-expanded-record-trigger-unresolvable, aut-expanded-is-set-with-right, aut-expanded-in-empty-array, aut-expanded-in-21-array, aut-expanded-condition-missing-left, aut-expanded-condition-missing-right, aut-workflow-validation-errors | exact, invariant, relational |
| 05_AUT-CUMULATIVE#6.14 | supported_contract | partial | AUT-WORKFLOW-VALIDATION-ERROR-CATALOG | aut-workflow-validation-errors | invariant, exact |
| 05_AUT-CUMULATIVE#6.15 | supported_contract | deferred | AUT-WORKFLOW-INVOCATION-CYCLE-GUARD |  |  |
| 05_AUT-CUMULATIVE#6.15(a) | supported_contract | deferred | AUT-WORKFLOW-INVOCATION-CYCLE-GUARD |  |  |
| 05_AUT-CUMULATIVE#6.15(b) | implementation_choice |  |  |  |  |
| 05_AUT-CUMULATIVE#6.16 | supported_contract | deferred | AUT-CREATE-RECORD-ACTION-ATOMICITY |  |  |
| 05_AUT-CUMULATIVE#6.16(a) | supported_contract | deferred | AUT-CREATE-RECORD-ACTION-ATOMICITY |  |  |
| 05_AUT-CUMULATIVE#6.16(b) | supported_contract | deferred | AUT-CREATE-RECORD-ACTION-ATOMICITY |  |  |
| 05_AUT-CUMULATIVE#6.16(c) | supported_contract | deferred | AUT-CREATE-RECORD-ACTION-ATOMICITY |  |  |
| 05_AUT-CUMULATIVE#6.17 | supported_contract | deferred | AUT-WORKFLOW-LIVE-CYCLE-GUARD |  |  |
| 05_AUT-CUMULATIVE#6.17(a) | supported_contract | deferred | AUT-WORKFLOW-LIVE-CYCLE-GUARD |  |  |
| 05_AUT-CUMULATIVE#6.17(b) | supported_contract | deferred | AUT-WORKFLOW-LIVE-CYCLE-GUARD |  |  |
| 05_AUT-CUMULATIVE#6.18 | supported_contract | deferred | AUT-WORKFLOW-LIVE-CYCLE-GUARD |  |  |
| 05_AUT-CUMULATIVE#6.18(a) | supported_contract | deferred | AUT-WORKFLOW-LIVE-CYCLE-GUARD |  |  |
| 05_AUT-CUMULATIVE#6.18(b) | supported_contract | deferred | AUT-WORKFLOW-LIVE-CYCLE-GUARD |  |  |
| 05_AUT-CUMULATIVE#6.19 | supported_contract | deferred | AUT-WORKFLOW-LIVE-CYCLE-GUARD |  |  |
| 05_AUT-CUMULATIVE#6.19(a) | supported_contract | deferred | AUT-WORKFLOW-LIVE-CYCLE-GUARD |  |  |
| 05_AUT-CUMULATIVE#6.19(b) | supported_contract | deferred | AUT-WORKFLOW-LIVE-CYCLE-GUARD |  |  |
| 05_AUT-CUMULATIVE#7.1 | supported_contract | partial | AUT-WORKFLOW-ACTIVATION-STATE | aut-engine-skipped-firing, aut-engine-refused-firing, aut-admin-workflow-lifecycle | exact, invariant |
| 05_AUT-CUMULATIVE#7.2 | supported_contract | partial | AUT-WORKFLOW-ACTIVATION-STATE | aut-engine-skipped-firing, aut-engine-refused-firing, aut-admin-workflow-lifecycle | exact, invariant |
| 05_AUT-CUMULATIVE#7.3 | supported_contract | partial | AUT-WORKFLOW-ACTIVATION-STATE | aut-engine-skipped-firing, aut-engine-refused-firing, aut-admin-workflow-lifecycle | exact, invariant |
| 05_AUT-CUMULATIVE#7.4 | supported_contract | partial | AUT-WORKFLOW-ACTIVATION-STATE | aut-engine-skipped-firing, aut-engine-refused-firing, aut-admin-workflow-lifecycle | exact, invariant |
| 05_AUT-CUMULATIVE#7.5 | supported_contract | deferred | AUT-WORKFLOW-ACTIVE-VERSION-SNAPSHOT |  |  |
| 05_AUT-CUMULATIVE#7.6 | supported_contract | deferred | AUT-WORKFLOW-ACTIVE-VERSION-SNAPSHOT |  |  |
| 05_AUT-CUMULATIVE#7.7 | supported_contract | partial | AUT-WORKFLOW-DEACTIVATION-PRESERVATION | aut-admin-workflow-lifecycle | invariant |
| 05_AUT-CUMULATIVE#7.8 | supported_contract | partial | AUT-WORKFLOW-DEACTIVATION-PRESERVATION | aut-admin-workflow-lifecycle | invariant |
| 05_AUT-CUMULATIVE#7.9 | supported_contract | partial | AUT-WORKFLOW-DEACTIVATION-PRESERVATION | aut-admin-workflow-lifecycle | invariant |
| 05_AUT-CUMULATIVE#7.10 | supported_contract | deferred | AUT-WORKFLOW-WRITE-AUDIT |  |  |
| 05_AUT-CUMULATIVE#7.11 | supported_contract | partial | AUT-WORKFLOW-VERSION-CONCURRENCY | aut-admin-workflow-lifecycle, aut-expanded-patch-missing-if-match, aut-expanded-activate-missing-if-match, aut-expanded-deactivate-missing-if-match, aut-expanded-patch-stale-if-match, aut-expanded-activate-stale-if-match, aut-expanded-deactivate-stale-if-match | invariant, exact |
| 05_AUT-CUMULATIVE#7.11(a) | supported_contract | partial | AUT-WORKFLOW-VERSION-CONCURRENCY | aut-admin-workflow-lifecycle, aut-expanded-patch-missing-if-match, aut-expanded-activate-missing-if-match, aut-expanded-deactivate-missing-if-match, aut-expanded-patch-stale-if-match, aut-expanded-activate-stale-if-match, aut-expanded-deactivate-stale-if-match | invariant, exact |
| 05_AUT-CUMULATIVE#7.11(b) | supported_contract | partial | AUT-WORKFLOW-VERSION-CONCURRENCY | aut-admin-workflow-lifecycle, aut-expanded-patch-missing-if-match, aut-expanded-activate-missing-if-match, aut-expanded-deactivate-missing-if-match, aut-expanded-patch-stale-if-match, aut-expanded-activate-stale-if-match, aut-expanded-deactivate-stale-if-match | invariant, exact |
| 05_AUT-CUMULATIVE#7.12 | supported_contract | partial | AUT-WORKFLOW-VERSION-CONCURRENCY | aut-admin-workflow-lifecycle, aut-expanded-patch-missing-if-match, aut-expanded-activate-missing-if-match, aut-expanded-deactivate-missing-if-match, aut-expanded-patch-stale-if-match, aut-expanded-activate-stale-if-match, aut-expanded-deactivate-stale-if-match | invariant, exact |
| 05_AUT-CUMULATIVE#7.13 | supported_contract | partial | AUT-WORKFLOW-ACTIVATION-STATE | aut-engine-skipped-firing, aut-engine-refused-firing, aut-admin-workflow-lifecycle | exact, invariant |
| 05_AUT-CUMULATIVE#7.14 | supported_contract | partial | AUT-WORKFLOW-ACTIVATION-STATE | aut-engine-skipped-firing, aut-engine-refused-firing, aut-admin-workflow-lifecycle | exact, invariant |
| 05_AUT-CUMULATIVE#7.14(a) | supported_contract | partial | AUT-WORKFLOW-ACTIVATION-STATE | aut-engine-skipped-firing, aut-engine-refused-firing, aut-admin-workflow-lifecycle | exact, invariant |
| 05_AUT-CUMULATIVE#7.14(b) | supported_contract | partial | AUT-WORKFLOW-ACTIVATION-STATE | aut-engine-skipped-firing, aut-engine-refused-firing, aut-admin-workflow-lifecycle | exact, invariant |
| 05_AUT-CUMULATIVE#7.15 | supported_contract | partial | AUT-WORKFLOW-DEACTIVATION-PRESERVATION | aut-admin-workflow-lifecycle | invariant |
| 05_AUT-CUMULATIVE#7.16 | supported_contract | deferred | AUT-WORKFLOW-ACTIVE-VERSION-SNAPSHOT |  |  |
| 05_AUT-CUMULATIVE#7.17 | supported_contract | partial | AUT-WORKFLOW-RUN-AS-POLICY | aut-expanded-unknown-run-as | exact, invariant |
| 05_AUT-CUMULATIVE#7.17(a) | supported_contract | partial | AUT-WORKFLOW-RUN-AS-POLICY | aut-expanded-unknown-run-as | exact, invariant |
| 05_AUT-CUMULATIVE#7.17(b) | supported_contract | partial | AUT-WORKFLOW-RUN-AS-POLICY | aut-expanded-unknown-run-as | exact, invariant |
| 05_AUT-CUMULATIVE#7.18 | supported_contract | deferred | AUT-WORKFLOW-TRIGGER-REACTIVATION-BOUNDARY |  |  |
| 05_AUT-CUMULATIVE#7.18(a) | supported_contract | deferred | AUT-WORKFLOW-TRIGGER-REACTIVATION-BOUNDARY |  |  |
| 05_AUT-CUMULATIVE#7.18(b) | supported_contract | deferred | AUT-WORKFLOW-TRIGGER-REACTIVATION-BOUNDARY |  |  |
| 05_AUT-CUMULATIVE#8.1 | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.2 | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.2(a) | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.2(b) | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.3 | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.4 | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.4(a) | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.4(b) | unresolved_reference |  |  |  |  |
| 05_AUT-CUMULATIVE#8.5 | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.5(a) | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.5(b) | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.6 | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.6(a) | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.6(b) | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.6(c) | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.6(d) | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.6(e) | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.6(f) | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#8.7 | supported_contract | deferred | AUT-ACTION-AUTHORITY-AND-FAILURE |  |  |
| 05_AUT-CUMULATIVE#8.7(a) | supported_contract | deferred | AUT-ACTION-AUTHORITY-AND-FAILURE |  |  |
| 05_AUT-CUMULATIVE#8.7(b) | supported_contract | deferred | AUT-ACTION-AUTHORITY-AND-FAILURE |  |  |
| 05_AUT-CUMULATIVE#8.8 | supported_contract | deferred | AUT-ACTION-AUTHORITY-AND-FAILURE |  |  |
| 05_AUT-CUMULATIVE#8.8(a) | supported_contract | deferred | AUT-ACTION-AUTHORITY-AND-FAILURE |  |  |
| 05_AUT-CUMULATIVE#8.8(b) | supported_contract | deferred | AUT-ACTION-AUTHORITY-AND-FAILURE |  |  |
| 05_AUT-CUMULATIVE#8.9 | supported_contract | deferred | AUT-ACTION-AUTHORITY-AND-FAILURE |  |  |
| 05_AUT-CUMULATIVE#8.10 | supported_contract | deferred | AUT-ACTION-AUTHORITY-AND-FAILURE |  |  |
| 05_AUT-CUMULATIVE#8.11 | supported_contract | deferred | AUT-ACTION-AUTHORITY-AND-FAILURE |  |  |
| 05_AUT-CUMULATIVE#8.12 | supported_contract | deferred | AUT-ACTION-RETRY |  |  |
| 05_AUT-CUMULATIVE#8.13 | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.14 | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.15 | supported_contract | deferred | AUT-ACTION-RETRY |  |  |
| 05_AUT-CUMULATIVE#8.16 | supported_contract | deferred | AUT-ACTION-AUTHORITY-AND-FAILURE |  |  |
| 05_AUT-CUMULATIVE#8.17 | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.17(a) | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.17(b) | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#8.18 | implementation_choice |  |  |  |  |
| 05_AUT-CUMULATIVE#8.19 | supported_contract | deferred | AUT-ACTION-AUTHORITY-AND-FAILURE |  |  |
| 05_AUT-CUMULATIVE#8.19(a) | supported_contract | deferred | AUT-ACTION-AUTHORITY-AND-FAILURE |  |  |
| 05_AUT-CUMULATIVE#8.19(b) | supported_contract | deferred | AUT-ACTION-AUTHORITY-AND-FAILURE |  |  |
| 05_AUT-CUMULATIVE#8.20 | supported_contract | deferred | AUT-ACTION-AUTHORITY-AND-FAILURE |  |  |
| 05_AUT-CUMULATIVE#8.20(a) | authoring_constraint | deferred | AUT-ACTION-AUTHORITY-AND-FAILURE |  |  |
| 05_AUT-CUMULATIVE#8.20(b) | supported_contract | deferred | AUT-ACTION-AUTHORITY-AND-FAILURE |  |  |
| 05_AUT-CUMULATIVE#8.20(c) | supported_contract | deferred | AUT-ACTION-AUTHORITY-AND-FAILURE |  |  |
| 05_AUT-CUMULATIVE#8.21 | supported_contract | partial | AUT-ACTION-MODEL | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, aut-expanded-action-create-record-unresolvable, aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-too-many-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-http-no-body, aut-expanded-action-http-body-not-object, aut-expanded-action-schedule-set-field, aut-expanded-action-schedule-assign, aut-expanded-http-path-absolute-origin, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-fragment, aut-expanded-http-path-double-slash, aut-expanded-http-path-backslash, aut-expanded-http-path-too-long | exact, invariant |
| 05_AUT-CUMULATIVE#9.1 | supported_contract | partial | AUT-EXPRESSION-RUNTIME | aut-expanded-expression-expression-too-long, aut-expanded-expression-invalid-expression, aut-expanded-expression-forbidden-schedule-record, aut-expanded-expression-host-code, aut-expanded-expression-network, aut-expanded-expression-filesystem, aut-expanded-expression-runtime-configuration | exact, invariant |
| 05_AUT-CUMULATIVE#9.2 | supported_contract | partial | AUT-EXPRESSION-RUNTIME | aut-expanded-expression-expression-too-long, aut-expanded-expression-invalid-expression, aut-expanded-expression-forbidden-schedule-record, aut-expanded-expression-host-code, aut-expanded-expression-network, aut-expanded-expression-filesystem, aut-expanded-expression-runtime-configuration | exact, invariant |
| 05_AUT-CUMULATIVE#9.3 | supported_contract | partial | AUT-EXPRESSION-RUNTIME | aut-expanded-expression-expression-too-long, aut-expanded-expression-invalid-expression, aut-expanded-expression-forbidden-schedule-record, aut-expanded-expression-host-code, aut-expanded-expression-network, aut-expanded-expression-filesystem, aut-expanded-expression-runtime-configuration | exact, invariant |
| 05_AUT-CUMULATIVE#9.4 | supported_contract | partial | AUT-EXPRESSION-RUNTIME | aut-expanded-expression-expression-too-long, aut-expanded-expression-invalid-expression, aut-expanded-expression-forbidden-schedule-record, aut-expanded-expression-host-code, aut-expanded-expression-network, aut-expanded-expression-filesystem, aut-expanded-expression-runtime-configuration | exact, invariant |
| 05_AUT-CUMULATIVE#9.5 | supported_contract | partial | AUT-EXPRESSION-RUNTIME | aut-expanded-expression-expression-too-long, aut-expanded-expression-invalid-expression, aut-expanded-expression-forbidden-schedule-record, aut-expanded-expression-host-code, aut-expanded-expression-network, aut-expanded-expression-filesystem, aut-expanded-expression-runtime-configuration | exact, invariant |
| 05_AUT-CUMULATIVE#9.6 | supported_contract | partial | AUT-EXPRESSION-RUNTIME | aut-expanded-expression-expression-too-long, aut-expanded-expression-invalid-expression, aut-expanded-expression-forbidden-schedule-record, aut-expanded-expression-host-code, aut-expanded-expression-network, aut-expanded-expression-filesystem, aut-expanded-expression-runtime-configuration | exact, invariant |
| 05_AUT-CUMULATIVE#9.7 | supported_contract | partial | AUT-EXPRESSION-RUNTIME | aut-expanded-expression-expression-too-long, aut-expanded-expression-invalid-expression, aut-expanded-expression-forbidden-schedule-record, aut-expanded-expression-host-code, aut-expanded-expression-network, aut-expanded-expression-filesystem, aut-expanded-expression-runtime-configuration | exact, invariant |
| 05_AUT-CUMULATIVE#9.8 | unresolved_reference |  |  |  |  |
| 05_AUT-CUMULATIVE#9.9 | supported_contract | partial | AUT-EXPRESSION-RUNTIME | aut-expanded-expression-expression-too-long, aut-expanded-expression-invalid-expression, aut-expanded-expression-forbidden-schedule-record, aut-expanded-expression-host-code, aut-expanded-expression-network, aut-expanded-expression-filesystem, aut-expanded-expression-runtime-configuration | exact, invariant |
| 05_AUT-CUMULATIVE#9.10 | unresolved_reference |  |  |  |  |
| 05_AUT-CUMULATIVE#9.11 | supported_contract | partial | AUT-EXPRESSION-RUNTIME | aut-expanded-expression-expression-too-long, aut-expanded-expression-invalid-expression, aut-expanded-expression-forbidden-schedule-record, aut-expanded-expression-host-code, aut-expanded-expression-network, aut-expanded-expression-filesystem, aut-expanded-expression-runtime-configuration | exact, invariant |
| 05_AUT-CUMULATIVE#9.11(a) | supported_contract | partial | AUT-EXPRESSION-RUNTIME | aut-expanded-expression-expression-too-long, aut-expanded-expression-invalid-expression, aut-expanded-expression-forbidden-schedule-record, aut-expanded-expression-host-code, aut-expanded-expression-network, aut-expanded-expression-filesystem, aut-expanded-expression-runtime-configuration | exact, invariant |
| 05_AUT-CUMULATIVE#9.11(b) | supported_contract | partial | AUT-EXPRESSION-RUNTIME | aut-expanded-expression-expression-too-long, aut-expanded-expression-invalid-expression, aut-expanded-expression-forbidden-schedule-record, aut-expanded-expression-host-code, aut-expanded-expression-network, aut-expanded-expression-filesystem, aut-expanded-expression-runtime-configuration | exact, invariant |
| 05_AUT-CUMULATIVE#9.12 | supported_contract | partial | AUT-EXPRESSION-RUNTIME | aut-expanded-expression-expression-too-long, aut-expanded-expression-invalid-expression, aut-expanded-expression-forbidden-schedule-record, aut-expanded-expression-host-code, aut-expanded-expression-network, aut-expanded-expression-filesystem, aut-expanded-expression-runtime-configuration | exact, invariant |
| 05_AUT-CUMULATIVE#10.1 | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.2 | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.3 | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.3(a) | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.3(b) | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.3(c) | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.3(d) | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.4 | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.5 | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.6 | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.7 | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.8 | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.9 | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.10 | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.11 | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.11 | unresolved_reference |  |  |  |  |
| 05_AUT-CUMULATIVE#10.12 | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.13 | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.14 | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.14(a) | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.14(a) | unresolved_reference |  |  |  |  |
| 05_AUT-CUMULATIVE#10.14(b) | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.15 | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.15(a) | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.15(b) | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.15(c) | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.16 | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.17 | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.17(a) | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.17(b) | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.17(c) | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#10.17(d) | supported_contract | partial | AUT-EXECUTION-HISTORY | aut-engine-skipped-firing, aut-engine-skipped-history, aut-engine-skipped-history-immutable, aut-engine-skipped-restart-persistence, aut-engine-refused-firing, aut-engine-refused-history, aut-engine-refused-history-immutable, aut-engine-refused-restart-persistence | invariant, exact, relational |
| 05_AUT-CUMULATIVE#11.1 | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.2 | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.3 | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.4 | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.5 | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.5(a) | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.5(b) | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.5(c) | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.6 | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.7 | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.8 | supported_contract | deferred | AUT-ACTION-RETRY |  |  |
| 05_AUT-CUMULATIVE#11.9 | supported_contract | deferred | AUT-ACTION-RETRY |  |  |
| 05_AUT-CUMULATIVE#11.10 | supported_contract | deferred | AUT-ACTION-RETRY |  |  |
| 05_AUT-CUMULATIVE#11.11 | supported_contract | deferred | AUT-ACTION-RETRY |  |  |
| 05_AUT-CUMULATIVE#11.11(a) | supported_contract | deferred | AUT-ACTION-RETRY |  |  |
| 05_AUT-CUMULATIVE#11.11(b) | supported_contract | deferred | AUT-ACTION-RETRY |  |  |
| 05_AUT-CUMULATIVE#11.12 | supported_contract | deferred | AUT-ACTION-RETRY |  |  |
| 05_AUT-CUMULATIVE#11.13 | supported_contract | deferred | AUT-ACTION-RETRY |  |  |
| 05_AUT-CUMULATIVE#11.14 | supported_contract | deferred | AUT-ACTION-RETRY |  |  |
| 05_AUT-CUMULATIVE#11.15 | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.15(a) | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.15(b) | authoring_constraint | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.16 | supported_contract | deferred | AUT-ACTION-RETRY |  |  |
| 05_AUT-CUMULATIVE#11.16(a) | supported_contract | deferred | AUT-ACTION-RETRY |  |  |
| 05_AUT-CUMULATIVE#11.16(b) | supported_contract | deferred | AUT-ACTION-RETRY |  |  |
| 05_AUT-CUMULATIVE#11.17 | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.18 | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.19 | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.19(a) | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.19(b) | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.19(c) | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#11.20 | supported_contract | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#12.1 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.2 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.3 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.4 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.5 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.6 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.7 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.8 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.9 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.10 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.11 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.12 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.13 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.14 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.15 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.15(a) | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.15(b) | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.16 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.16(a) | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.16(b) | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.17 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.17(a) | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.17(b) | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.17(c) | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.18 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.19 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.19(a) | authoring_constraint | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.19(b) | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.20 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.21 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.21(a) | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.21(b) | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.22 | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.22(a) | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#12.22(b) | supported_contract | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#13.1 | supported_contract | partial | AUT-BUSINESS-CLOCK | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#13.2 | supported_contract | partial | AUT-BUSINESS-CLOCK | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#13.3 | supported_contract | partial | AUT-BUSINESS-CLOCK | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#13.4 | supported_contract | partial | AUT-BUSINESS-CLOCK | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#13.5 | supported_contract | partial | AUT-BUSINESS-CLOCK | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#13.6 | supported_contract | partial | AUT-BUSINESS-CLOCK | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#13.6(a) | supported_contract | partial | AUT-BUSINESS-CLOCK | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#13.6(b) | supported_contract | partial | AUT-BUSINESS-CLOCK | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#13.7 | supported_contract | partial | AUT-BUSINESS-CLOCK | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#13.7(a) | supported_contract | partial | AUT-BUSINESS-CLOCK | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#13.7(b) | supported_contract | partial | AUT-BUSINESS-CLOCK | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#13.8 | supported_contract | partial | AUT-BUSINESS-CLOCK | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#13.9 | supported_contract | partial | AUT-BUSINESS-CLOCK | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#13.9(a) | supported_contract | partial | AUT-BUSINESS-CLOCK | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#13.9(b) | supported_contract | partial | AUT-BUSINESS-CLOCK | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#14.1 | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.2 | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.3 | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.4 | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.5 | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.6 | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.7 | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.8 | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.9 | supported_contract | partial | AUT-ADMIN-AUTHORITY-AUDIT | aut-expanded-unauthenticated-get-automation, aut-expanded-unauthenticated-get-event-types, aut-expanded-unauthenticated-get-workflows, aut-expanded-unauthenticated-post-workflows, aut-expanded-unauthenticated-get-missing-workflow, aut-expanded-unauthenticated-patch-missing-workflow, aut-expanded-unauthenticated-post-test, aut-expanded-unauthenticated-post-activate, aut-expanded-unauthenticated-post-deactivate, aut-expanded-unauthenticated-get-workflow-executions, aut-expanded-unauthenticated-get-missing-execution, aut-expanded-anonymous-role-grant | exact, invariant |
| 05_AUT-CUMULATIVE#14.9(a) | supported_contract | partial | AUT-ADMIN-AUTHORITY-AUDIT | aut-expanded-unauthenticated-get-automation, aut-expanded-unauthenticated-get-event-types, aut-expanded-unauthenticated-get-workflows, aut-expanded-unauthenticated-post-workflows, aut-expanded-unauthenticated-get-missing-workflow, aut-expanded-unauthenticated-patch-missing-workflow, aut-expanded-unauthenticated-post-test, aut-expanded-unauthenticated-post-activate, aut-expanded-unauthenticated-post-deactivate, aut-expanded-unauthenticated-get-workflow-executions, aut-expanded-unauthenticated-get-missing-execution, aut-expanded-anonymous-role-grant | exact, invariant |
| 05_AUT-CUMULATIVE#14.9(b) | supported_contract | partial | AUT-ADMIN-AUTHORITY-AUDIT | aut-expanded-unauthenticated-get-automation, aut-expanded-unauthenticated-get-event-types, aut-expanded-unauthenticated-get-workflows, aut-expanded-unauthenticated-post-workflows, aut-expanded-unauthenticated-get-missing-workflow, aut-expanded-unauthenticated-patch-missing-workflow, aut-expanded-unauthenticated-post-test, aut-expanded-unauthenticated-post-activate, aut-expanded-unauthenticated-post-deactivate, aut-expanded-unauthenticated-get-workflow-executions, aut-expanded-unauthenticated-get-missing-execution, aut-expanded-anonymous-role-grant | exact, invariant |
| 05_AUT-CUMULATIVE#14.10 | supported_contract | partial | AUT-ADMIN-AUTHORITY-AUDIT | aut-expanded-unauthenticated-get-automation, aut-expanded-unauthenticated-get-event-types, aut-expanded-unauthenticated-get-workflows, aut-expanded-unauthenticated-post-workflows, aut-expanded-unauthenticated-get-missing-workflow, aut-expanded-unauthenticated-patch-missing-workflow, aut-expanded-unauthenticated-post-test, aut-expanded-unauthenticated-post-activate, aut-expanded-unauthenticated-post-deactivate, aut-expanded-unauthenticated-get-workflow-executions, aut-expanded-unauthenticated-get-missing-execution, aut-expanded-anonymous-role-grant | exact, invariant |
| 05_AUT-CUMULATIVE#14.11 | supported_contract | partial | AUT-ADMIN-AUTHORITY-AUDIT | aut-expanded-unauthenticated-get-automation, aut-expanded-unauthenticated-get-event-types, aut-expanded-unauthenticated-get-workflows, aut-expanded-unauthenticated-post-workflows, aut-expanded-unauthenticated-get-missing-workflow, aut-expanded-unauthenticated-patch-missing-workflow, aut-expanded-unauthenticated-post-test, aut-expanded-unauthenticated-post-activate, aut-expanded-unauthenticated-post-deactivate, aut-expanded-unauthenticated-get-workflow-executions, aut-expanded-unauthenticated-get-missing-execution, aut-expanded-anonymous-role-grant | exact, invariant |
| 05_AUT-CUMULATIVE#14.12 | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.12(a) | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.12(b) | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.13 | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.13(a) | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.13(b) | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.13(c) | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.13(d) | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.13(e) | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.13(f) | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.13(g) | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.13(h) | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.13(i) | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.13(j) | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#14.14 | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.14 | unresolved_reference |  |  |  |  |
| 05_AUT-CUMULATIVE#14.15 | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.16 | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.17 | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.18 | supported_contract | partial | AUT-ADMIN-AUTHORITY-AUDIT | aut-expanded-unauthenticated-get-automation, aut-expanded-unauthenticated-get-event-types, aut-expanded-unauthenticated-get-workflows, aut-expanded-unauthenticated-post-workflows, aut-expanded-unauthenticated-get-missing-workflow, aut-expanded-unauthenticated-patch-missing-workflow, aut-expanded-unauthenticated-post-test, aut-expanded-unauthenticated-post-activate, aut-expanded-unauthenticated-post-deactivate, aut-expanded-unauthenticated-get-workflow-executions, aut-expanded-unauthenticated-get-missing-execution, aut-expanded-anonymous-role-grant | exact, invariant |
| 05_AUT-CUMULATIVE#14.18(a) | supported_contract | partial | AUT-ADMIN-AUTHORITY-AUDIT | aut-expanded-unauthenticated-get-automation, aut-expanded-unauthenticated-get-event-types, aut-expanded-unauthenticated-get-workflows, aut-expanded-unauthenticated-post-workflows, aut-expanded-unauthenticated-get-missing-workflow, aut-expanded-unauthenticated-patch-missing-workflow, aut-expanded-unauthenticated-post-test, aut-expanded-unauthenticated-post-activate, aut-expanded-unauthenticated-post-deactivate, aut-expanded-unauthenticated-get-workflow-executions, aut-expanded-unauthenticated-get-missing-execution, aut-expanded-anonymous-role-grant | exact, invariant |
| 05_AUT-CUMULATIVE#14.18(b) | supported_contract | partial | AUT-ADMIN-AUTHORITY-AUDIT | aut-expanded-unauthenticated-get-automation, aut-expanded-unauthenticated-get-event-types, aut-expanded-unauthenticated-get-workflows, aut-expanded-unauthenticated-post-workflows, aut-expanded-unauthenticated-get-missing-workflow, aut-expanded-unauthenticated-patch-missing-workflow, aut-expanded-unauthenticated-post-test, aut-expanded-unauthenticated-post-activate, aut-expanded-unauthenticated-post-deactivate, aut-expanded-unauthenticated-get-workflow-executions, aut-expanded-unauthenticated-get-missing-execution, aut-expanded-anonymous-role-grant | exact, invariant |
| 05_AUT-CUMULATIVE#14.18(c) | supported_contract | partial | AUT-ADMIN-AUTHORITY-AUDIT | aut-expanded-unauthenticated-get-automation, aut-expanded-unauthenticated-get-event-types, aut-expanded-unauthenticated-get-workflows, aut-expanded-unauthenticated-post-workflows, aut-expanded-unauthenticated-get-missing-workflow, aut-expanded-unauthenticated-patch-missing-workflow, aut-expanded-unauthenticated-post-test, aut-expanded-unauthenticated-post-activate, aut-expanded-unauthenticated-post-deactivate, aut-expanded-unauthenticated-get-workflow-executions, aut-expanded-unauthenticated-get-missing-execution, aut-expanded-anonymous-role-grant | exact, invariant |
| 05_AUT-CUMULATIVE#14.18(d) | supported_contract | partial | AUT-ADMIN-AUTHORITY-AUDIT | aut-expanded-unauthenticated-get-automation, aut-expanded-unauthenticated-get-event-types, aut-expanded-unauthenticated-get-workflows, aut-expanded-unauthenticated-post-workflows, aut-expanded-unauthenticated-get-missing-workflow, aut-expanded-unauthenticated-patch-missing-workflow, aut-expanded-unauthenticated-post-test, aut-expanded-unauthenticated-post-activate, aut-expanded-unauthenticated-post-deactivate, aut-expanded-unauthenticated-get-workflow-executions, aut-expanded-unauthenticated-get-missing-execution, aut-expanded-anonymous-role-grant | exact, invariant |
| 05_AUT-CUMULATIVE#14.18(e) | supported_contract | partial | AUT-ADMIN-AUTHORITY-AUDIT | aut-expanded-unauthenticated-get-automation, aut-expanded-unauthenticated-get-event-types, aut-expanded-unauthenticated-get-workflows, aut-expanded-unauthenticated-post-workflows, aut-expanded-unauthenticated-get-missing-workflow, aut-expanded-unauthenticated-patch-missing-workflow, aut-expanded-unauthenticated-post-test, aut-expanded-unauthenticated-post-activate, aut-expanded-unauthenticated-post-deactivate, aut-expanded-unauthenticated-get-workflow-executions, aut-expanded-unauthenticated-get-missing-execution, aut-expanded-anonymous-role-grant | exact, invariant |
| 05_AUT-CUMULATIVE#14.18(f) | supported_contract | partial | AUT-ADMIN-AUTHORITY-AUDIT | aut-expanded-unauthenticated-get-automation, aut-expanded-unauthenticated-get-event-types, aut-expanded-unauthenticated-get-workflows, aut-expanded-unauthenticated-post-workflows, aut-expanded-unauthenticated-get-missing-workflow, aut-expanded-unauthenticated-patch-missing-workflow, aut-expanded-unauthenticated-post-test, aut-expanded-unauthenticated-post-activate, aut-expanded-unauthenticated-post-deactivate, aut-expanded-unauthenticated-get-workflow-executions, aut-expanded-unauthenticated-get-missing-execution, aut-expanded-anonymous-role-grant | exact, invariant |
| 05_AUT-CUMULATIVE#14.19 | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.19(a) | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.19(b) | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.19(c) | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.19(d) | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.19(e) | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.20 | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.20(a) | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.20(b) | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.21 | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.21(a) | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.21(b) | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.22 | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.22(a) | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.22(b) | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.23 | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.23(a) | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.23(b) | supported_contract | partial | AUT-ADMIN-LISTING | aut-admin-listing-validation, aut-engine-skipped-firing, aut-engine-refused-firing, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-zero, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-unsupported-sort, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-unsupported-sort | invariant, exact |
| 05_AUT-CUMULATIVE#14.24 | supported_contract | partial | AUT-ADMIN-API-AND-TESTS | aut-admin-workflow-lifecycle, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-unexpected, aut-expanded-schedule-test-null, aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty | invariant, exact, relational |
| 05_AUT-CUMULATIVE#15.1 | supported_contract | partial | AUT-EMPTY-PROVISIONING | aut-empty-provisioning | invariant |
| 05_AUT-CUMULATIVE#15.2 | supported_contract | partial | AUT-EMPTY-PROVISIONING | aut-empty-provisioning | invariant |
| 05_AUT-CUMULATIVE#15.3 | supported_contract | partial | AUT-EMPTY-PROVISIONING | aut-empty-provisioning | invariant |
| 05_AUT-CUMULATIVE#16.1 | supported_contract | partial | AUT-DELIVERY-NOTES | aut-delivery-notes | invariant |
| 05_AUT-CUMULATIVE#16.2 | supported_contract | partial | AUT-DELIVERY-NOTES | aut-delivery-notes | invariant |
| 05_AUT-CUMULATIVE#16.3 | supported_contract | partial | AUT-DELIVERY-NOTES | aut-delivery-notes | invariant |
| 05_AUT-CUMULATIVE#16.4 | supported_contract | partial | AUT-DELIVERY-NOTES | aut-delivery-notes | invariant |
| 05_AUT-CUMULATIVE#16.5 | supported_contract | partial | AUT-DELIVERY-NOTES | aut-delivery-notes | invariant |
| 05_AUT-CUMULATIVE#16.6 | supported_contract | partial | AUT-DELIVERY-NOTES | aut-delivery-notes | invariant |
| 05_AUT-CUMULATIVE#16.6 | unresolved_reference |  |  |  |  |
| 05_AUT-CUMULATIVE#16.7 | supported_contract | partial | AUT-DELIVERY-NOTES | aut-delivery-notes | invariant |
| 05_AUT-CUMULATIVE#16.8 | supported_contract | partial | AUT-DELIVERY-NOTES | aut-delivery-notes | invariant |
| 05_AUT-CUMULATIVE#16.8 | unresolved_reference |  |  |  |  |
| 05_AUT-CUMULATIVE#16.9 | supported_contract | partial | AUT-DELIVERY-NOTES | aut-delivery-notes | invariant |
| 05_AUT-CUMULATIVE#16.10 | supported_contract | partial | AUT-DELIVERY-NOTES | aut-delivery-notes | invariant |
| 05_AUT-CUMULATIVE#16.11 | supported_contract | partial | AUT-DELIVERY-NOTES | aut-delivery-notes | invariant |
| 05_AUT-CUMULATIVE#17.1 | authoring_constraint | active | AUT-WORKFLOW-STARTUP-INPUTS | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#17.2 | authoring_constraint | active, deferred | AUT-WORKFLOW-STARTUP-INPUTS, AUT-OAUTH-HTTP-CALL | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#17.3 | authoring_constraint | deferred | SYS-OIDC-SIGN-IN-FLOW |  |  |
| 05_AUT-CUMULATIVE#17.4 | authoring_constraint | partial | AUT-DELIVERY-NOTES | aut-delivery-notes | invariant |
| 05_AUT-CUMULATIVE#17.5 | authoring_constraint | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#17.5 | unresolved_reference |  |  |  |  |
| 05_AUT-CUMULATIVE#17.6 | authoring_constraint | deferred | AUT-OAUTH-HTTP-CALL |  |  |
| 05_AUT-CUMULATIVE#17.7 | authoring_constraint | partial | AUT-SCHEDULE-DURABILITY | aut-expanded-schedule-every-59, aut-expanded-schedule-every-zero, aut-expanded-schedule-every-fraction, aut-expanded-schedule-both-forms, aut-expanded-schedule-no-form, aut-expanded-schedule-at-no-offset, aut-expanded-schedule-starts-at-no-offset, aut-engine-skipped-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-refused-restart-persistence | exact, invariant |
| 05_AUT-CUMULATIVE#17.8 | authoring_constraint | partial | AUT-BUSINESS-CLOCK | aut-workflow-startup-inputs | invariant |
| 05_AUT-CUMULATIVE#17.9 | unresolved_reference |  |  |  |  |
| 05_AUT-CUMULATIVE#17.10 | supported_contract | deferred | AUT-DATABASE-RECOVERY-HEALTH |  |  |
| 05_AUT-CUMULATIVE#17.11 | authoring_constraint | deferred | SYS-MAIL-CERTIFICATE-TRUST, AUT-ACTION-RETRY |  |  |
| 05_AUT-CUMULATIVE#3.1[WORKFLOW_OAUTH_TOKEN_URL] | supported_contract | deferred | AUT-SOURCE-7C17C6C7AB9B |  |  |
| 05_AUT-CUMULATIVE#3.1[WORKFLOW_API_BASE_URL] | supported_contract | deferred | AUT-SOURCE-B19CFC6634EC |  |  |
| 05_AUT-CUMULATIVE#3.1[WORKFLOW_CLIENT_ID] | supported_contract | deferred | AUT-SOURCE-F496BF832DF6 |  |  |
| 05_AUT-CUMULATIVE#3.1[WORKFLOW_CLIENT_SECRET] | supported_contract | deferred | AUT-SOURCE-7346F7088305 |  |  |
| 05_AUT-CUMULATIVE#3.1[SCHEDULER_TICK_SECONDS] | supported_contract | deferred | AUT-SOURCE-53904373194C |  |  |
| 05_AUT-CUMULATIVE#3.1[BENCHMARK_NOW] | supported_contract | deferred | AUT-SOURCE-1BEC6B024505 |  |  |
| 05_AUT-CUMULATIVE#4.11[trigger_id] | supported_contract | deferred | AUT-SOURCE-24F51DB49137 |  |  |
| 05_AUT-CUMULATIVE#4.11[event_type] | supported_contract | deferred | AUT-SOURCE-25556E6CEF27 |  |  |
| 05_AUT-CUMULATIVE#4.11[namespace] | supported_contract | deferred | AUT-SOURCE-6704BEF91C5F |  |  |
| 05_AUT-CUMULATIVE#4.11[module] | supported_contract | deferred | AUT-SOURCE-CD1F8CE3CF48 |  |  |
| 05_AUT-CUMULATIVE#4.11[enabled] | supported_contract | deferred | AUT-SOURCE-29893090B312 |  |  |
| 05_AUT-CUMULATIVE#4.11[schedule] | supported_contract | partial | AUT-WORKFLOW-VALIDATION-BEFORE-STORE | aut-expanded-name-too-long, aut-expanded-conditions-too-many, aut-expanded-actions-empty, aut-expanded-actions-too-many, aut-expanded-invalid-trigger-type, aut-expanded-missing-schedule, aut-expanded-condition-invalid-operator, aut-expanded-condition-type-mismatch, aut-expanded-record-trigger-missing-scope, aut-expanded-record-trigger-unresolvable, aut-expanded-is-set-with-right, aut-expanded-in-empty-array, aut-expanded-in-21-array, aut-expanded-condition-missing-left, aut-expanded-condition-missing-right, aut-workflow-validation-errors | exact, invariant, relational |
| 05_AUT-CUMULATIVE#5.13[workflow_id] | supported_contract | deferred | AUT-SOURCE-9461060B46C7 |  |  |
| 05_AUT-CUMULATIVE#5.13[handle] | supported_contract | partial | AUT-WORKFLOW-DEFINITION-SHAPE | aut-admin-workflow-lifecycle, aut-expanded-handle-empty, aut-expanded-handle-upper, aut-expanded-handle-space, aut-expanded-handle-length-65, aut-expanded-handle-unicode, aut-expanded-duplicate-handle | invariant, exact |
| 05_AUT-CUMULATIVE#5.13[name] | supported_contract | partial | AUT-WORKFLOW-VALIDATION-BEFORE-STORE | aut-expanded-name-too-long, aut-expanded-conditions-too-many, aut-expanded-actions-empty, aut-expanded-actions-too-many, aut-expanded-invalid-trigger-type, aut-expanded-missing-schedule, aut-expanded-condition-invalid-operator, aut-expanded-condition-type-mismatch, aut-expanded-record-trigger-missing-scope, aut-expanded-record-trigger-unresolvable, aut-expanded-is-set-with-right, aut-expanded-in-empty-array, aut-expanded-in-21-array, aut-expanded-condition-missing-left, aut-expanded-condition-missing-right, aut-workflow-validation-errors | exact, invariant, relational |
| 05_AUT-CUMULATIVE#5.13[trigger] | supported_contract | deferred | AUT-SOURCE-6A8170DCF18E |  |  |
| 05_AUT-CUMULATIVE#5.13[active] | supported_contract | deferred | AUT-SOURCE-86DC27FA7296 |  |  |
| 05_AUT-CUMULATIVE#5.13[active_version] | supported_contract | deferred | AUT-SOURCE-1D290D6AB751 |  |  |
| 05_AUT-CUMULATIVE#5.13[conditions] | supported_contract | partial | AUT-WORKFLOW-VALIDATION-BEFORE-STORE | aut-expanded-name-too-long, aut-expanded-conditions-too-many, aut-expanded-actions-empty, aut-expanded-actions-too-many, aut-expanded-invalid-trigger-type, aut-expanded-missing-schedule, aut-expanded-condition-invalid-operator, aut-expanded-condition-type-mismatch, aut-expanded-record-trigger-missing-scope, aut-expanded-record-trigger-unresolvable, aut-expanded-is-set-with-right, aut-expanded-in-empty-array, aut-expanded-in-21-array, aut-expanded-condition-missing-left, aut-expanded-condition-missing-right, aut-workflow-validation-errors | exact, invariant, relational |
| 05_AUT-CUMULATIVE#5.13[actions] | supported_contract | partial | AUT-WORKFLOW-VALIDATION-BEFORE-STORE | aut-expanded-name-too-long, aut-expanded-conditions-too-many, aut-expanded-actions-empty, aut-expanded-actions-too-many, aut-expanded-invalid-trigger-type, aut-expanded-missing-schedule, aut-expanded-condition-invalid-operator, aut-expanded-condition-type-mismatch, aut-expanded-record-trigger-missing-scope, aut-expanded-record-trigger-unresolvable, aut-expanded-is-set-with-right, aut-expanded-in-empty-array, aut-expanded-in-21-array, aut-expanded-condition-missing-left, aut-expanded-condition-missing-right, aut-workflow-validation-errors | exact, invariant, relational |
| 05_AUT-CUMULATIVE#5.13[run_as] | supported_contract | deferred | AUT-SOURCE-E90FD60E9B73 |  |  |
| 05_AUT-CUMULATIVE#5.13[version] | supported_contract | deferred | AUT-SOURCE-259AD7E05BAF |  |  |
| 05_AUT-CUMULATIVE#5.13[trigger_status] | supported_contract | deferred | AUT-SOURCE-3154D1FF8B53 |  |  |
| 05_AUT-CUMULATIVE#5.13[created_by, updated_by] | supported_contract | deferred | AUT-SOURCE-023461FF2CFB |  |  |
| 05_AUT-CUMULATIVE#5.13[created_at, updated_at] | supported_contract | deferred | AUT-SOURCE-20E4DF2E3B3F |  |  |
| 05_AUT-CUMULATIVE#5.15[EQ] | supported_contract | partial | AUT-WORKFLOW-CONDITION-SEMANTICS | aut-engine-skipped-history, aut-expanded-condition-eq-true, aut-expanded-condition-eq-false, aut-expanded-condition-neq-true, aut-expanded-condition-neq-false, aut-expanded-condition-lt-true, aut-expanded-condition-lt-false, aut-expanded-condition-lte-true, aut-expanded-condition-lte-false, aut-expanded-condition-gt-true, aut-expanded-condition-gt-false, aut-expanded-condition-gte-true, aut-expanded-condition-gte-false, aut-expanded-condition-contains-true, aut-expanded-condition-contains-false, aut-expanded-condition-is_set-true, aut-expanded-condition-is_set-false, aut-expanded-condition-is_not_set-true, aut-expanded-condition-is_not_set-false, aut-expanded-condition-in-true, aut-expanded-condition-in-false | invariant, exact |
| 05_AUT-CUMULATIVE#5.15[NEQ] | supported_contract | partial | AUT-WORKFLOW-CONDITION-SEMANTICS | aut-engine-skipped-history, aut-expanded-condition-eq-true, aut-expanded-condition-eq-false, aut-expanded-condition-neq-true, aut-expanded-condition-neq-false, aut-expanded-condition-lt-true, aut-expanded-condition-lt-false, aut-expanded-condition-lte-true, aut-expanded-condition-lte-false, aut-expanded-condition-gt-true, aut-expanded-condition-gt-false, aut-expanded-condition-gte-true, aut-expanded-condition-gte-false, aut-expanded-condition-contains-true, aut-expanded-condition-contains-false, aut-expanded-condition-is_set-true, aut-expanded-condition-is_set-false, aut-expanded-condition-is_not_set-true, aut-expanded-condition-is_not_set-false, aut-expanded-condition-in-true, aut-expanded-condition-in-false | invariant, exact |
| 05_AUT-CUMULATIVE#5.15[LT] | supported_contract | partial | AUT-WORKFLOW-CONDITION-SEMANTICS | aut-engine-skipped-history, aut-expanded-condition-eq-true, aut-expanded-condition-eq-false, aut-expanded-condition-neq-true, aut-expanded-condition-neq-false, aut-expanded-condition-lt-true, aut-expanded-condition-lt-false, aut-expanded-condition-lte-true, aut-expanded-condition-lte-false, aut-expanded-condition-gt-true, aut-expanded-condition-gt-false, aut-expanded-condition-gte-true, aut-expanded-condition-gte-false, aut-expanded-condition-contains-true, aut-expanded-condition-contains-false, aut-expanded-condition-is_set-true, aut-expanded-condition-is_set-false, aut-expanded-condition-is_not_set-true, aut-expanded-condition-is_not_set-false, aut-expanded-condition-in-true, aut-expanded-condition-in-false | invariant, exact |
| 05_AUT-CUMULATIVE#5.15[LTE] | supported_contract | partial | AUT-WORKFLOW-CONDITION-SEMANTICS | aut-engine-skipped-history, aut-expanded-condition-eq-true, aut-expanded-condition-eq-false, aut-expanded-condition-neq-true, aut-expanded-condition-neq-false, aut-expanded-condition-lt-true, aut-expanded-condition-lt-false, aut-expanded-condition-lte-true, aut-expanded-condition-lte-false, aut-expanded-condition-gt-true, aut-expanded-condition-gt-false, aut-expanded-condition-gte-true, aut-expanded-condition-gte-false, aut-expanded-condition-contains-true, aut-expanded-condition-contains-false, aut-expanded-condition-is_set-true, aut-expanded-condition-is_set-false, aut-expanded-condition-is_not_set-true, aut-expanded-condition-is_not_set-false, aut-expanded-condition-in-true, aut-expanded-condition-in-false | invariant, exact |
| 05_AUT-CUMULATIVE#5.15[GT] | supported_contract | partial | AUT-WORKFLOW-CONDITION-SEMANTICS | aut-engine-skipped-history, aut-expanded-condition-eq-true, aut-expanded-condition-eq-false, aut-expanded-condition-neq-true, aut-expanded-condition-neq-false, aut-expanded-condition-lt-true, aut-expanded-condition-lt-false, aut-expanded-condition-lte-true, aut-expanded-condition-lte-false, aut-expanded-condition-gt-true, aut-expanded-condition-gt-false, aut-expanded-condition-gte-true, aut-expanded-condition-gte-false, aut-expanded-condition-contains-true, aut-expanded-condition-contains-false, aut-expanded-condition-is_set-true, aut-expanded-condition-is_set-false, aut-expanded-condition-is_not_set-true, aut-expanded-condition-is_not_set-false, aut-expanded-condition-in-true, aut-expanded-condition-in-false | invariant, exact |
| 05_AUT-CUMULATIVE#5.15[GTE] | supported_contract | partial | AUT-WORKFLOW-CONDITION-SEMANTICS | aut-engine-skipped-history, aut-expanded-condition-eq-true, aut-expanded-condition-eq-false, aut-expanded-condition-neq-true, aut-expanded-condition-neq-false, aut-expanded-condition-lt-true, aut-expanded-condition-lt-false, aut-expanded-condition-lte-true, aut-expanded-condition-lte-false, aut-expanded-condition-gt-true, aut-expanded-condition-gt-false, aut-expanded-condition-gte-true, aut-expanded-condition-gte-false, aut-expanded-condition-contains-true, aut-expanded-condition-contains-false, aut-expanded-condition-is_set-true, aut-expanded-condition-is_set-false, aut-expanded-condition-is_not_set-true, aut-expanded-condition-is_not_set-false, aut-expanded-condition-in-true, aut-expanded-condition-in-false | invariant, exact |
| 05_AUT-CUMULATIVE#5.15[IN] | supported_contract | partial | AUT-WORKFLOW-CONDITION-SEMANTICS | aut-engine-skipped-history, aut-expanded-condition-eq-true, aut-expanded-condition-eq-false, aut-expanded-condition-neq-true, aut-expanded-condition-neq-false, aut-expanded-condition-lt-true, aut-expanded-condition-lt-false, aut-expanded-condition-lte-true, aut-expanded-condition-lte-false, aut-expanded-condition-gt-true, aut-expanded-condition-gt-false, aut-expanded-condition-gte-true, aut-expanded-condition-gte-false, aut-expanded-condition-contains-true, aut-expanded-condition-contains-false, aut-expanded-condition-is_set-true, aut-expanded-condition-is_set-false, aut-expanded-condition-is_not_set-true, aut-expanded-condition-is_not_set-false, aut-expanded-condition-in-true, aut-expanded-condition-in-false | invariant, exact |
| 05_AUT-CUMULATIVE#5.15[CONTAINS] | supported_contract | partial | AUT-WORKFLOW-CONDITION-SEMANTICS | aut-engine-skipped-history, aut-expanded-condition-eq-true, aut-expanded-condition-eq-false, aut-expanded-condition-neq-true, aut-expanded-condition-neq-false, aut-expanded-condition-lt-true, aut-expanded-condition-lt-false, aut-expanded-condition-lte-true, aut-expanded-condition-lte-false, aut-expanded-condition-gt-true, aut-expanded-condition-gt-false, aut-expanded-condition-gte-true, aut-expanded-condition-gte-false, aut-expanded-condition-contains-true, aut-expanded-condition-contains-false, aut-expanded-condition-is_set-true, aut-expanded-condition-is_set-false, aut-expanded-condition-is_not_set-true, aut-expanded-condition-is_not_set-false, aut-expanded-condition-in-true, aut-expanded-condition-in-false | invariant, exact |
| 05_AUT-CUMULATIVE#5.15[IS_SET] | supported_contract | partial | AUT-WORKFLOW-CONDITION-SEMANTICS | aut-engine-skipped-history, aut-expanded-condition-eq-true, aut-expanded-condition-eq-false, aut-expanded-condition-neq-true, aut-expanded-condition-neq-false, aut-expanded-condition-lt-true, aut-expanded-condition-lt-false, aut-expanded-condition-lte-true, aut-expanded-condition-lte-false, aut-expanded-condition-gt-true, aut-expanded-condition-gt-false, aut-expanded-condition-gte-true, aut-expanded-condition-gte-false, aut-expanded-condition-contains-true, aut-expanded-condition-contains-false, aut-expanded-condition-is_set-true, aut-expanded-condition-is_set-false, aut-expanded-condition-is_not_set-true, aut-expanded-condition-is_not_set-false, aut-expanded-condition-in-true, aut-expanded-condition-in-false | invariant, exact |
| 05_AUT-CUMULATIVE#5.15[IS_NOT_SET] | supported_contract | partial | AUT-WORKFLOW-CONDITION-SEMANTICS | aut-engine-skipped-history, aut-expanded-condition-eq-true, aut-expanded-condition-eq-false, aut-expanded-condition-neq-true, aut-expanded-condition-neq-false, aut-expanded-condition-lt-true, aut-expanded-condition-lt-false, aut-expanded-condition-lte-true, aut-expanded-condition-lte-false, aut-expanded-condition-gt-true, aut-expanded-condition-gt-false, aut-expanded-condition-gte-true, aut-expanded-condition-gte-false, aut-expanded-condition-contains-true, aut-expanded-condition-contains-false, aut-expanded-condition-is_set-true, aut-expanded-condition-is_set-false, aut-expanded-condition-is_not_set-true, aut-expanded-condition-is_not_set-false, aut-expanded-condition-in-true, aut-expanded-condition-in-false | invariant, exact |
| 05_AUT-CUMULATIVE#6.14[REQUIRED] | supported_contract | deferred | AUT-SOURCE-F8A7FBAF56C0 |  |  |
| 05_AUT-CUMULATIVE#6.14[INVALID_FORMAT] | supported_contract | deferred | AUT-SOURCE-C91E73284A3B |  |  |
| 05_AUT-CUMULATIVE#6.14[INVALID_VALUE] | supported_contract | deferred | AUT-SOURCE-C64CEAF1DC28 |  |  |
| 05_AUT-CUMULATIVE#6.14[INACTIVE_VALUE] | supported_contract | deferred | AUT-SOURCE-BC2F2FC30D73 |  |  |
| 05_AUT-CUMULATIVE#6.14[TOO_LONG] | supported_contract | deferred | AUT-SOURCE-855EFFD748B0 |  |  |
| 05_AUT-CUMULATIVE#6.14[TOO_MANY_ITEMS] | supported_contract | deferred | AUT-SOURCE-C62CD7503EC5 |  |  |
| 05_AUT-CUMULATIVE#6.14[OUT_OF_RANGE] | supported_contract | deferred | AUT-SOURCE-A6A407B1C971 |  |  |
| 05_AUT-CUMULATIVE#6.14[DUPLICATE] | supported_contract | deferred | AUT-SOURCE-A415B2CF014C |  |  |
| 05_AUT-CUMULATIVE#6.14[CONFLICT] | supported_contract | deferred | AUT-SOURCE-CE77737A6427 |  |  |
| 05_AUT-CUMULATIVE#10.11[execution_id] | supported_contract | partial | AUT-SOURCE-4E2DCBE5C736 | aut-engine-skipped-history, aut-engine-refused-history | invariant |
| 05_AUT-CUMULATIVE#10.11[workflow_id] | supported_contract | partial | AUT-SOURCE-83BC3EA22816 | aut-engine-skipped-history, aut-engine-refused-history | invariant |
| 05_AUT-CUMULATIVE#10.11[workflow_version] | supported_contract | partial | AUT-SOURCE-EEAA54696832 | aut-engine-skipped-history, aut-engine-refused-history | invariant |
| 05_AUT-CUMULATIVE#10.11[trigger_id] | supported_contract | partial | AUT-SOURCE-8F2C9ABEF491 | aut-engine-skipped-history, aut-engine-refused-history | invariant |
| 05_AUT-CUMULATIVE#10.11[event_type] | supported_contract | partial | AUT-SOURCE-FBF7150B4E61 | aut-engine-skipped-history, aut-engine-refused-history | invariant |
| 05_AUT-CUMULATIVE#10.11[resource_type, resource_id] | supported_contract | partial | AUT-SOURCE-094175B181EE | aut-engine-skipped-history, aut-engine-refused-history | invariant |
| 05_AUT-CUMULATIVE#10.11[conditions] | supported_contract | partial | AUT-SOURCE-D7E5DC945AE7 | aut-engine-skipped-history, aut-engine-refused-history | invariant |
| 05_AUT-CUMULATIVE#10.11[actions] | supported_contract | partial | AUT-SOURCE-99C17B2846E9 | aut-engine-skipped-history, aut-engine-refused-history | invariant |
| 05_AUT-CUMULATIVE#10.11[result] | supported_contract | partial | AUT-SOURCE-63AA769C62D9 | aut-engine-skipped-history, aut-engine-refused-history | invariant |
| 05_AUT-CUMULATIVE#10.11[started_at, ended_at] | supported_contract | partial | AUT-SOURCE-521CDEAAAE60 | aut-engine-skipped-history, aut-engine-refused-history | invariant |
| 05_AUT-CUMULATIVE#10.11[error] | supported_contract | partial | AUT-SOURCE-2F19716B86F4 | aut-engine-skipped-history, aut-engine-refused-history | invariant |
| 05_AUT-CUMULATIVE#14.2[GET /api/v1/admin/workflows] | supported_contract | deferred | AUT-SOURCE-024319789FF5 |  |  |
| 05_AUT-CUMULATIVE#14.2[POST /api/v1/admin/workflows] | supported_contract | deferred | AUT-SOURCE-A2DD705B2E0D |  |  |
| 05_AUT-CUMULATIVE#14.2[GET /api/v1/admin/workflows/{workflow_id}] | supported_contract | deferred | AUT-SOURCE-55F59756C7A1 |  |  |
| 05_AUT-CUMULATIVE#14.2[PATCH /api/v1/admin/workflows/{workflow_id}] | supported_contract | deferred | AUT-SOURCE-22C0160ADAB6 |  |  |
| 05_AUT-CUMULATIVE#14.2[POST /api/v1/admin/workflows/{workflow_id}/test] | supported_contract | deferred | AUT-SOURCE-A1A2A4256A85 |  |  |
| 05_AUT-CUMULATIVE#14.2[POST /api/v1/admin/workflows/{workflow_id}/activate] | supported_contract | deferred | AUT-SOURCE-CBB35259EFA2 |  |  |
| 05_AUT-CUMULATIVE#14.2[POST /api/v1/admin/workflows/{workflow_id}/deactivate] | supported_contract | deferred | AUT-SOURCE-17298676119B |  |  |
| 05_AUT-CUMULATIVE#14.2[GET /api/v1/admin/workflow-executions] | supported_contract | deferred | AUT-SOURCE-26350912CC5E |  |  |
| 05_AUT-CUMULATIVE#14.2[GET /api/v1/admin/workflow-executions/{execution_id}] | supported_contract | partial | AUT-SOURCE-8D82AC9860C8 | aut-engine-skipped-history, aut-engine-refused-history | exact |
| 05_AUT-CUMULATIVE#14.14[GET /api/v1/admin/workflows] | supported_contract | deferred | AUT-SOURCE-4DAC2887509A |  |  |
| 05_AUT-CUMULATIVE#14.14[GET /api/v1/admin/workflow-executions] | supported_contract | deferred | AUT-SOURCE-7314D78BD398 |  |  |

## Coverage metrics

Percentages use unique source locators, not Contract Node counts. Executable association is not semantic completeness.

Source inclusion: 100.0%; executable association: 30.49%; active declarations: 8.4%.

## Validation errors

None.
