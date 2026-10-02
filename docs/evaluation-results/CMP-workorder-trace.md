# 04_CMP-CUMULATIVE work order / evaluator trace

Status: **valid**. Mapping is not proof that a runtime assertion passed.

Clauses: {"01_FND-CUMULATIVE"=>178, "02_SYS-CUMULATIVE"=>417, "03_DATA-CUMULATIVE"=>282, "04_CMP-CUMULATIVE"=>280}; contracts: 584; cases: 148; assertions: 802.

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
| 04_CMP-CUMULATIVE#2.21 | supported_contract | partial | CMP-FILTER-ERROR-DISTINCTION | cmp-expanded-filter-numeric-type, cmp-expanded-filter-operator, cmp-expanded-filter-syntax, cmp-expanded-filter-no-match | exact, invariant |
| 04_CMP-CUMULATIVE#2.22 | supported_contract | deferred | CMP-RECORD-EVENT-COMMIT |  |  |
| 04_CMP-CUMULATIVE#2.23 | supported_contract | active | CMP-RECORD-VALIDATION-ATOMICITY | cmp-record-validation-and-atomicity, cmp-record-lifecycle-and-concurrency, cmp-expanded-integer-fraction, cmp-expanded-integer-string, cmp-expanded-integer-below, cmp-expanded-integer-above | exact, invariant |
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
| 04_CMP-CUMULATIVE#4.6 | supported_contract | active | CMP-NAMESPACE-ADMIN-API | cmp-namespace-admin-and-staff-api, cmp-expanded-fixture, cmp-expanded-import-empty-setup | exact, invariant, alternative |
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
| 04_CMP-CUMULATIVE#5.10 | supported_contract | active | CMP-MODULE-ADMIN-API | cmp-module-schema-and-admin-api, cmp-record-lifecycle-and-concurrency, cmp-field-evolution-preserves-record-values, cmp-expanded-fixture | exact, invariant, alternative |
| 04_CMP-CUMULATIVE#5.11 | supported_contract | active | CMP-FIELD-EVOLUTION-PRESERVATION | cmp-field-evolution-preserves-record-values | exact, invariant |
| 04_CMP-CUMULATIVE#5.12 | supported_contract | active | CMP-FIELD-EVOLUTION-PRESERVATION | cmp-field-evolution-preserves-record-values | exact, invariant |
| 04_CMP-CUMULATIVE#5.13 | supported_contract | active | CMP-INACTIVE-FIELD-WRITE-SEMANTICS | cmp-field-evolution-preserves-record-values | invariant |
| 04_CMP-CUMULATIVE#5.14 | supported_contract | active | CMP-FIELD-EVOLUTION-PRESERVATION | cmp-field-evolution-preserves-record-values | exact, invariant |
| 04_CMP-CUMULATIVE#5.15 | supported_contract | partial | CMP-FIELD-DESTRUCTIVE-CHANGE-GUARD | cmp-expanded-schema-destructive-remove, cmp-expanded-schema-destructive-incompatible-type | exact, invariant |
| 04_CMP-CUMULATIVE#5.16 | supported_contract | partial | CMP-FIELD-DESTRUCTIVE-CHANGE-GUARD | cmp-expanded-schema-destructive-remove, cmp-expanded-schema-destructive-incompatible-type | exact, invariant |
| 04_CMP-CUMULATIVE#5.17 | supported_contract | partial | CMP-FIELD-DESTRUCTIVE-CHANGE-GUARD | cmp-expanded-schema-destructive-remove, cmp-expanded-schema-destructive-incompatible-type | exact, invariant |
| 04_CMP-CUMULATIVE#5.18 | supported_contract | partial | CMP-MODULE-CHANGE-ATOMICITY | cmp-expanded-schema-destructive-remove, cmp-expanded-schema-destructive-incompatible-type | invariant |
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
| 04_CMP-CUMULATIVE#6.3 | supported_contract | partial | CMP-FIELD-FORMAT-RANGE-VALIDATION | cmp-record-validation-and-atomicity, cmp-expanded-integer-fraction, cmp-expanded-integer-string, cmp-expanded-integer-below, cmp-expanded-integer-above, cmp-expanded-numeric-min, cmp-expanded-numeric-max | invariant, exact |
| 04_CMP-CUMULATIVE#6.4 | supported_contract | partial | CMP-FIELD-FORMAT-RANGE-VALIDATION | cmp-record-validation-and-atomicity, cmp-expanded-integer-fraction, cmp-expanded-integer-string, cmp-expanded-integer-below, cmp-expanded-integer-above, cmp-expanded-numeric-min, cmp-expanded-numeric-max | invariant, exact |
| 04_CMP-CUMULATIVE#6.5 | supported_contract | active | CMP-SELECT-VOCABULARY-VALIDATION | cmp-record-validation-and-atomicity | invariant |
| 04_CMP-CUMULATIVE#6.6 | supported_contract | active | CMP-SELECT-VOCABULARY-VALIDATION | cmp-record-validation-and-atomicity | invariant |
| 04_CMP-CUMULATIVE#6.7 | supported_contract | deferred | CMP-FIELD-UNIQUENESS-CARDINALITY |  |  |
| 04_CMP-CUMULATIVE#6.8 | supported_contract | deferred | CMP-FIELD-UNIQUENESS-CARDINALITY |  |  |
| 04_CMP-CUMULATIVE#6.9 | supported_contract | deferred | CMP-REFERENCE-FIELD-VALIDATION |  |  |
| 04_CMP-CUMULATIVE#6.10 | supported_contract | deferred | CMP-REFERENCE-FIELD-VALIDATION |  |  |
| 04_CMP-CUMULATIVE#6.11 | supported_contract | active | CMP-RECORD-VALIDATION-ATOMICITY | cmp-record-validation-and-atomicity, cmp-record-lifecycle-and-concurrency, cmp-expanded-integer-fraction, cmp-expanded-integer-string, cmp-expanded-integer-below, cmp-expanded-integer-above | exact, invariant |
| 04_CMP-CUMULATIVE#6.12 | supported_contract | active | CMP-RECORD-VALIDATION-ATOMICITY | cmp-record-validation-and-atomicity, cmp-record-lifecycle-and-concurrency, cmp-expanded-integer-fraction, cmp-expanded-integer-string, cmp-expanded-integer-below, cmp-expanded-integer-above | exact, invariant |
| 04_CMP-CUMULATIVE#6.13 | supported_contract | active | CMP-VALIDATION-ERROR-ORDER | cmp-record-validation-and-atomicity | invariant |
| 04_CMP-CUMULATIVE#6.14 | supported_contract | active | CMP-VALIDATION-ERROR-PATH | cmp-record-lifecycle-and-concurrency, cmp-record-validation-and-atomicity | invariant |
| 04_CMP-CUMULATIVE#7.1 | supported_contract | active | CMP-RECORD-CRUD-API | cmp-record-lifecycle-and-concurrency, cmp-expanded-fixture, cmp-expanded-attachment-parent-deleted, cmp-field-evolution-preserves-record-values | exact, alternative |
| 04_CMP-CUMULATIVE#7.2 | supported_contract | active | CMP-RECORD-CRUD-API | cmp-record-lifecycle-and-concurrency, cmp-expanded-fixture, cmp-expanded-attachment-parent-deleted, cmp-field-evolution-preserves-record-values | exact, alternative |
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
| 04_CMP-CUMULATIVE#9.1 | supported_contract | partial | CMP-MODULE-PERMISSION-RULES | cmp-expanded-permission-read | invariant |
| 04_CMP-CUMULATIVE#9.2 | implementation_choice |  |  |  |  |
| 04_CMP-CUMULATIVE#9.3 | supported_contract | partial | CMP-MODULE-PERMISSION-RULES | cmp-expanded-permission-read | invariant |
| 04_CMP-CUMULATIVE#9.4 | supported_contract | deferred | CMP-RECORD-SCOPE-ENFORCEMENT |  |  |
| 04_CMP-CUMULATIVE#9.5 | supported_contract | deferred | CMP-RECORD-SCOPE-ENFORCEMENT |  |  |
| 04_CMP-CUMULATIVE#9.6 | supported_contract | deferred | CMP-RECORD-SCOPE-ENFORCEMENT |  |  |
| 04_CMP-CUMULATIVE#9.7 | supported_contract | deferred | CMP-RECORD-SCOPE-ENFORCEMENT |  |  |
| 04_CMP-CUMULATIVE#9.8 | supported_contract | deferred | CMP-PERMISSION-CHANGE-EFFECTIVE |  |  |
| 04_CMP-CUMULATIVE#9.9 | supported_contract | partial | CMP-PERMISSION-ADMIN-API | cmp-expanded-permission-read, cmp-expanded-permission-update | exact |
| 04_CMP-CUMULATIVE#9.10 | supported_contract | deferred | CMP-PERMISSION-CHANGE-AUDIT |  |  |
| 04_CMP-CUMULATIVE#9.11 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#10.1 | supported_contract | partial | CMP-RECORD-LIST-SHAPE | cmp-record-lifecycle-and-concurrency, cmp-expanded-filter-operator-eq, cmp-expanded-filter-operator-ne, cmp-expanded-filter-operator-lt, cmp-expanded-filter-operator-le, cmp-expanded-filter-operator-gt, cmp-expanded-filter-operator-ge, cmp-expanded-filter-operator-in, cmp-expanded-filter-operator-present, cmp-expanded-list-shape | exact, invariant |
| 04_CMP-CUMULATIVE#10.2 | supported_contract | partial | CMP-RECORD-LIST-SHAPE | cmp-record-lifecycle-and-concurrency, cmp-expanded-filter-operator-eq, cmp-expanded-filter-operator-ne, cmp-expanded-filter-operator-lt, cmp-expanded-filter-operator-le, cmp-expanded-filter-operator-gt, cmp-expanded-filter-operator-ge, cmp-expanded-filter-operator-in, cmp-expanded-filter-operator-present, cmp-expanded-list-shape | exact, invariant |
| 04_CMP-CUMULATIVE#10.3 | supported_contract | partial | CMP-RECORD-LIST-SHAPE | cmp-record-lifecycle-and-concurrency, cmp-expanded-filter-operator-eq, cmp-expanded-filter-operator-ne, cmp-expanded-filter-operator-lt, cmp-expanded-filter-operator-le, cmp-expanded-filter-operator-gt, cmp-expanded-filter-operator-ge, cmp-expanded-filter-operator-in, cmp-expanded-filter-operator-present, cmp-expanded-list-shape | exact, invariant |
| 04_CMP-CUMULATIVE#10.4 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#10.5 | supported_contract | partial | CMP-FILTER-FIELD-VALIDATION | cmp-expanded-filter-unknown, cmp-expanded-sort-undeclared | exact, invariant |
| 04_CMP-CUMULATIVE#10.6 | supported_contract | partial | CMP-RECORD-LIST-PAGING | cmp-expanded-page-size-zero, cmp-expanded-page-size-overflow, cmp-expanded-page-size-text, cmp-expanded-page-size-fraction, cmp-expanded-page-size-negative, cmp-expanded-page-size-1, cmp-expanded-page-size-100 | exact, invariant |
| 04_CMP-CUMULATIVE#10.7 | supported_contract | partial | CMP-RECORD-LIST-PAGING | cmp-expanded-page-size-zero, cmp-expanded-page-size-overflow, cmp-expanded-page-size-text, cmp-expanded-page-size-fraction, cmp-expanded-page-size-negative, cmp-expanded-page-size-1, cmp-expanded-page-size-100 | exact, invariant |
| 04_CMP-CUMULATIVE#10.8 | supported_contract | partial | CMP-RECORD-LIST-SORTING | cmp-expanded-sort-four, cmp-expanded-sort-file, cmp-expanded-sort-default | exact, invariant |
| 04_CMP-CUMULATIVE#10.9 | supported_contract | partial | CMP-FILTER-FIELD-VALIDATION | cmp-expanded-filter-unknown, cmp-expanded-sort-undeclared | exact, invariant |
| 04_CMP-CUMULATIVE#10.10 | supported_contract | partial | CMP-RECORD-LIST-SORTING | cmp-expanded-sort-four, cmp-expanded-sort-file, cmp-expanded-sort-default | exact, invariant |
| 04_CMP-CUMULATIVE#10.11 | supported_contract | partial | CMP-RECORD-LIST-PAGING | cmp-expanded-page-size-zero, cmp-expanded-page-size-overflow, cmp-expanded-page-size-text, cmp-expanded-page-size-fraction, cmp-expanded-page-size-negative, cmp-expanded-page-size-1, cmp-expanded-page-size-100 | exact, invariant |
| 04_CMP-CUMULATIVE#10.12 | supported_contract | partial | CMP-RECORD-LIST-PAGING | cmp-expanded-page-size-zero, cmp-expanded-page-size-overflow, cmp-expanded-page-size-text, cmp-expanded-page-size-fraction, cmp-expanded-page-size-negative, cmp-expanded-page-size-1, cmp-expanded-page-size-100 | exact, invariant |
| 04_CMP-CUMULATIVE#10.13 | authoring_constraint | partial | CMP-RECORD-LIST-SHAPE, CMP-FILTER-FIELD-VALIDATION | cmp-record-lifecycle-and-concurrency, cmp-expanded-filter-operator-eq, cmp-expanded-filter-operator-ne, cmp-expanded-filter-operator-lt, cmp-expanded-filter-operator-le, cmp-expanded-filter-operator-gt, cmp-expanded-filter-operator-ge, cmp-expanded-filter-operator-in, cmp-expanded-filter-operator-present, cmp-expanded-list-shape, cmp-expanded-filter-unknown, cmp-expanded-sort-undeclared | exact, invariant |
| 04_CMP-CUMULATIVE#10.14 | supported_contract | deferred | CMP-FILE-FIELD-FILTER |  |  |
| 04_CMP-CUMULATIVE#10.15 | authoring_constraint | partial | CMP-RECORD-LIST-SHAPE | cmp-record-lifecycle-and-concurrency, cmp-expanded-filter-operator-eq, cmp-expanded-filter-operator-ne, cmp-expanded-filter-operator-lt, cmp-expanded-filter-operator-le, cmp-expanded-filter-operator-gt, cmp-expanded-filter-operator-ge, cmp-expanded-filter-operator-in, cmp-expanded-filter-operator-present, cmp-expanded-list-shape | exact, invariant |
| 04_CMP-CUMULATIVE#10.16 | supported_contract | partial | CMP-RECORD-LIST-SHAPE | cmp-record-lifecycle-and-concurrency, cmp-expanded-filter-operator-eq, cmp-expanded-filter-operator-ne, cmp-expanded-filter-operator-lt, cmp-expanded-filter-operator-le, cmp-expanded-filter-operator-gt, cmp-expanded-filter-operator-ge, cmp-expanded-filter-operator-in, cmp-expanded-filter-operator-present, cmp-expanded-list-shape | exact, invariant |
| 04_CMP-CUMULATIVE#10.17 | supported_contract | partial | CMP-RECORD-LIST-SORTING | cmp-expanded-sort-four, cmp-expanded-sort-file, cmp-expanded-sort-default | exact, invariant |
| 04_CMP-CUMULATIVE#10.18 | authoring_constraint |  |  |  |  |
| 04_CMP-CUMULATIVE#10.19 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#11.1 | supported_contract | partial | CMP-PAGE-MODEL | cmp-expanded-page-create, cmp-expanded-page-read, cmp-expanded-page-block-record_list, cmp-expanded-page-block-record_detail, cmp-expanded-page-block-chart, cmp-expanded-page-block-content, cmp-expanded-page-block-file | invariant, exact |
| 04_CMP-CUMULATIVE#11.2 | supported_contract | partial | CMP-PAGE-MODEL | cmp-expanded-page-create, cmp-expanded-page-read, cmp-expanded-page-block-record_list, cmp-expanded-page-block-record_detail, cmp-expanded-page-block-chart, cmp-expanded-page-block-content, cmp-expanded-page-block-file | invariant, exact |
| 04_CMP-CUMULATIVE#11.3 | supported_contract | partial | CMP-PAGE-MODEL | cmp-expanded-page-create, cmp-expanded-page-read, cmp-expanded-page-block-record_list, cmp-expanded-page-block-record_detail, cmp-expanded-page-block-chart, cmp-expanded-page-block-content, cmp-expanded-page-block-file | invariant, exact |
| 04_CMP-CUMULATIVE#11.4 | supported_contract | partial | CMP-PAGE-MODEL | cmp-expanded-page-create, cmp-expanded-page-read, cmp-expanded-page-block-record_list, cmp-expanded-page-block-record_detail, cmp-expanded-page-block-chart, cmp-expanded-page-block-content, cmp-expanded-page-block-file | invariant, exact |
| 04_CMP-CUMULATIVE#11.5 | supported_contract | partial | CMP-PAGE-MODEL | cmp-expanded-page-create, cmp-expanded-page-read, cmp-expanded-page-block-record_list, cmp-expanded-page-block-record_detail, cmp-expanded-page-block-chart, cmp-expanded-page-block-content, cmp-expanded-page-block-file | invariant, exact |
| 04_CMP-CUMULATIVE#11.6 | supported_contract | partial | CMP-PAGE-MODEL | cmp-expanded-page-create, cmp-expanded-page-read, cmp-expanded-page-block-record_list, cmp-expanded-page-block-record_detail, cmp-expanded-page-block-chart, cmp-expanded-page-block-content, cmp-expanded-page-block-file | invariant, exact |
| 04_CMP-CUMULATIVE#11.7 | supported_contract | partial | CMP-PAGE-MODEL | cmp-expanded-page-create, cmp-expanded-page-read, cmp-expanded-page-block-record_list, cmp-expanded-page-block-record_detail, cmp-expanded-page-block-chart, cmp-expanded-page-block-content, cmp-expanded-page-block-file | invariant, exact |
| 04_CMP-CUMULATIVE#11.8 | supported_contract | partial | CMP-PAGE-ADMIN-API | cmp-expanded-page-create, cmp-expanded-page-update | exact |
| 04_CMP-CUMULATIVE#11.9 | supported_contract | partial | CMP-STAFF-NAVIGATION-API | cmp-expanded-navigation | exact |
| 04_CMP-CUMULATIVE#11.10 | supported_contract | deferred | CMP-PAGE-NAVIGATION-AUTHORIZATION |  |  |
| 04_CMP-CUMULATIVE#11.11 | supported_contract | deferred | CMP-PAGE-NAVIGATION-AUTHORIZATION |  |  |
| 04_CMP-CUMULATIVE#11.12 | supported_contract | deferred | CMP-PAGE-NAVIGATION-AUTHORIZATION |  |  |
| 04_CMP-CUMULATIVE#11.13 | supported_contract | partial | CMP-PAGE-CONCURRENCY | cmp-expanded-page-version-missing, cmp-expanded-page-version-stale | exact |
| 04_CMP-CUMULATIVE#11.14 | supported_contract | deferred | CMP-PAGE-DELETE-NAVIGATION |  |  |
| 04_CMP-CUMULATIVE#11.15 | supported_contract | partial | CMP-PAGE-DIRECT-READ | cmp-expanded-page-read | exact |
| 04_CMP-CUMULATIVE#11.16 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#12.1 | supported_contract | partial | CMP-CHART-DEFINITION | cmp-expanded-chart-count, cmp-expanded-chart-sum, cmp-expanded-chart-avg, cmp-expanded-chart-min, cmp-expanded-chart-max | invariant |
| 04_CMP-CUMULATIVE#12.2 | supported_contract | partial | CMP-CHART-DEFINITION | cmp-expanded-chart-count, cmp-expanded-chart-sum, cmp-expanded-chart-avg, cmp-expanded-chart-min, cmp-expanded-chart-max | invariant |
| 04_CMP-CUMULATIVE#12.3 | supported_contract | partial | CMP-CHART-DEFINITION | cmp-expanded-chart-count, cmp-expanded-chart-sum, cmp-expanded-chart-avg, cmp-expanded-chart-min, cmp-expanded-chart-max | invariant |
| 04_CMP-CUMULATIVE#12.4 | supported_contract | partial | CMP-CHART-DEFINITION | cmp-expanded-chart-count, cmp-expanded-chart-sum, cmp-expanded-chart-avg, cmp-expanded-chart-min, cmp-expanded-chart-max | invariant |
| 04_CMP-CUMULATIVE#12.5 | supported_contract | partial | CMP-CHART-DEFINITION | cmp-expanded-chart-count, cmp-expanded-chart-sum, cmp-expanded-chart-avg, cmp-expanded-chart-min, cmp-expanded-chart-max | invariant |
| 04_CMP-CUMULATIVE#12.6 | supported_contract | partial | CMP-CHART-DEFINITION | cmp-expanded-chart-count, cmp-expanded-chart-sum, cmp-expanded-chart-avg, cmp-expanded-chart-min, cmp-expanded-chart-max | invariant |
| 04_CMP-CUMULATIVE#12.7 | supported_contract | partial | CMP-CHART-ADMIN-API | cmp-expanded-chart-count, cmp-expanded-chart-sum, cmp-expanded-chart-avg, cmp-expanded-chart-min, cmp-expanded-chart-max | exact |
| 04_CMP-CUMULATIVE#12.8 | supported_contract | partial | CMP-CHART-REPORT-SCOPE | cmp-expanded-chart-report | exact |
| 04_CMP-CUMULATIVE#12.9 | supported_contract | partial | CMP-CHART-REPORT-SCOPE | cmp-expanded-chart-report | exact |
| 04_CMP-CUMULATIVE#12.10 | supported_contract | partial | CMP-CHART-REPORT-SCOPE | cmp-expanded-chart-report | exact |
| 04_CMP-CUMULATIVE#12.11 | supported_contract | partial | CMP-CHART-INACTIVE-FIELD-REJECTION | cmp-expanded-chart-invalid-unknown-dimension, cmp-expanded-chart-invalid-unknown-metric, cmp-expanded-chart-invalid-nonnumeric-metric | exact, invariant |
| 04_CMP-CUMULATIVE#12.12 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#12.13 | authoring_constraint | partial | CMP-CHART-INACTIVE-FIELD-REJECTION | cmp-expanded-chart-invalid-unknown-dimension, cmp-expanded-chart-invalid-unknown-metric, cmp-expanded-chart-invalid-nonnumeric-metric | exact, invariant |
| 04_CMP-CUMULATIVE#13.1 | supported_contract | partial | CMP-ATTACHMENT-METADATA | cmp-expanded-attachment-sensitivity-public, cmp-expanded-attachment-sensitivity-internal, cmp-expanded-attachment-sensitivity-restricted, cmp-expanded-attachment-download-setup | exact, invariant |
| 04_CMP-CUMULATIVE#13.2 | supported_contract | partial | CMP-ATTACHMENT-METADATA | cmp-expanded-attachment-sensitivity-public, cmp-expanded-attachment-sensitivity-internal, cmp-expanded-attachment-sensitivity-restricted, cmp-expanded-attachment-download-setup | exact, invariant |
| 04_CMP-CUMULATIVE#13.3 | supported_contract | partial | CMP-ATTACHMENT-METADATA | cmp-expanded-attachment-sensitivity-public, cmp-expanded-attachment-sensitivity-internal, cmp-expanded-attachment-sensitivity-restricted, cmp-expanded-attachment-download-setup | exact, invariant |
| 04_CMP-CUMULATIVE#13.4 | supported_contract | partial | CMP-ATTACHMENT-METADATA | cmp-expanded-attachment-sensitivity-public, cmp-expanded-attachment-sensitivity-internal, cmp-expanded-attachment-sensitivity-restricted, cmp-expanded-attachment-download-setup | exact, invariant |
| 04_CMP-CUMULATIVE#13.5 | supported_contract | partial | CMP-ATTACHMENT-VALIDATION-INTEGRITY | cmp-expanded-attachment-sensitivity-invalid, cmp-expanded-attachment-base64-invalid, cmp-expanded-attachment-count-overflow, cmp-expanded-attachment-empty-name, cmp-expanded-attachment-name-overflow, cmp-expanded-attachment-name-1, cmp-expanded-attachment-name-120, cmp-expanded-attachment-media-unsupported, cmp-expanded-attachment-media-jpeg, cmp-expanded-attachment-media-png, cmp-expanded-attachment-media-pdf, cmp-expanded-attachment-media-text, cmp-expanded-attachment-media-docx | exact |
| 04_CMP-CUMULATIVE#13.6 | supported_contract | partial | CMP-ATTACHMENT-VALIDATION-INTEGRITY | cmp-expanded-attachment-sensitivity-invalid, cmp-expanded-attachment-base64-invalid, cmp-expanded-attachment-count-overflow, cmp-expanded-attachment-empty-name, cmp-expanded-attachment-name-overflow, cmp-expanded-attachment-name-1, cmp-expanded-attachment-name-120, cmp-expanded-attachment-media-unsupported, cmp-expanded-attachment-media-jpeg, cmp-expanded-attachment-media-png, cmp-expanded-attachment-media-pdf, cmp-expanded-attachment-media-text, cmp-expanded-attachment-media-docx | exact |
| 04_CMP-CUMULATIVE#13.7 | supported_contract | partial | CMP-ATTACHMENT-VALIDATION-INTEGRITY | cmp-expanded-attachment-sensitivity-invalid, cmp-expanded-attachment-base64-invalid, cmp-expanded-attachment-count-overflow, cmp-expanded-attachment-empty-name, cmp-expanded-attachment-name-overflow, cmp-expanded-attachment-name-1, cmp-expanded-attachment-name-120, cmp-expanded-attachment-media-unsupported, cmp-expanded-attachment-media-jpeg, cmp-expanded-attachment-media-png, cmp-expanded-attachment-media-pdf, cmp-expanded-attachment-media-text, cmp-expanded-attachment-media-docx | exact |
| 04_CMP-CUMULATIVE#13.8 | supported_contract | partial | CMP-ATTACHMENT-VALIDATION-INTEGRITY | cmp-expanded-attachment-sensitivity-invalid, cmp-expanded-attachment-base64-invalid, cmp-expanded-attachment-count-overflow, cmp-expanded-attachment-empty-name, cmp-expanded-attachment-name-overflow, cmp-expanded-attachment-name-1, cmp-expanded-attachment-name-120, cmp-expanded-attachment-media-unsupported, cmp-expanded-attachment-media-jpeg, cmp-expanded-attachment-media-png, cmp-expanded-attachment-media-pdf, cmp-expanded-attachment-media-text, cmp-expanded-attachment-media-docx | exact |
| 04_CMP-CUMULATIVE#13.9 | supported_contract | partial | CMP-ATTACHMENT-VALIDATION-INTEGRITY | cmp-expanded-attachment-sensitivity-invalid, cmp-expanded-attachment-base64-invalid, cmp-expanded-attachment-count-overflow, cmp-expanded-attachment-empty-name, cmp-expanded-attachment-name-overflow, cmp-expanded-attachment-name-1, cmp-expanded-attachment-name-120, cmp-expanded-attachment-media-unsupported, cmp-expanded-attachment-media-jpeg, cmp-expanded-attachment-media-png, cmp-expanded-attachment-media-pdf, cmp-expanded-attachment-media-text, cmp-expanded-attachment-media-docx | exact |
| 04_CMP-CUMULATIVE#13.10 | supported_contract | partial | CMP-ATTACHMENT-VALIDATION-INTEGRITY | cmp-expanded-attachment-sensitivity-invalid, cmp-expanded-attachment-base64-invalid, cmp-expanded-attachment-count-overflow, cmp-expanded-attachment-empty-name, cmp-expanded-attachment-name-overflow, cmp-expanded-attachment-name-1, cmp-expanded-attachment-name-120, cmp-expanded-attachment-media-unsupported, cmp-expanded-attachment-media-jpeg, cmp-expanded-attachment-media-png, cmp-expanded-attachment-media-pdf, cmp-expanded-attachment-media-text, cmp-expanded-attachment-media-docx | exact |
| 04_CMP-CUMULATIVE#13.11 | supported_contract | partial | CMP-ATTACHMENT-VALIDATION-INTEGRITY | cmp-expanded-attachment-sensitivity-invalid, cmp-expanded-attachment-base64-invalid, cmp-expanded-attachment-count-overflow, cmp-expanded-attachment-empty-name, cmp-expanded-attachment-name-overflow, cmp-expanded-attachment-name-1, cmp-expanded-attachment-name-120, cmp-expanded-attachment-media-unsupported, cmp-expanded-attachment-media-jpeg, cmp-expanded-attachment-media-png, cmp-expanded-attachment-media-pdf, cmp-expanded-attachment-media-text, cmp-expanded-attachment-media-docx | exact |
| 04_CMP-CUMULATIVE#13.12 | supported_contract | partial | CMP-ATTACHMENT-READ-AUTHORIZATION | cmp-expanded-attachment-download | exact |
| 04_CMP-CUMULATIVE#13.13 | supported_contract | partial | CMP-ATTACHMENT-READ-AUTHORIZATION | cmp-expanded-attachment-download | exact |
| 04_CMP-CUMULATIVE#13.14 | supported_contract | partial | CMP-ATTACHMENT-READ-AUTHORIZATION | cmp-expanded-attachment-download | exact |
| 04_CMP-CUMULATIVE#13.15 | supported_contract | partial | CMP-ATTACHMENT-READ-AUTHORIZATION | cmp-expanded-attachment-download | exact |
| 04_CMP-CUMULATIVE#13.16 | supported_contract | partial | CMP-ATTACHMENT-DELETION-ACCESS | cmp-expanded-attachment-parent-deleted | exact |
| 04_CMP-CUMULATIVE#13.17 | supported_contract | partial | CMP-ATTACHMENT-DOWNLOAD-REPRESENTATION | cmp-expanded-attachment-download | invariant |
| 04_CMP-CUMULATIVE#13.18 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#14.1 | supported_contract | partial | CMP-COMMENT-MODEL | cmp-expanded-comment-internal, cmp-expanded-comment-shared, cmp-expanded-comment-immutable-setup, cmp-expanded-comment-invalid-visibility, cmp-expanded-comment-empty, cmp-expanded-comment-min, cmp-expanded-comment-max, cmp-expanded-comment-overflow, cmp-expanded-comment-no-patch, cmp-expanded-comment-no-delete | exact, invariant, alternative, relational |
| 04_CMP-CUMULATIVE#14.2 | supported_contract | partial | CMP-COMMENT-MODEL | cmp-expanded-comment-internal, cmp-expanded-comment-shared, cmp-expanded-comment-immutable-setup, cmp-expanded-comment-invalid-visibility, cmp-expanded-comment-empty, cmp-expanded-comment-min, cmp-expanded-comment-max, cmp-expanded-comment-overflow, cmp-expanded-comment-no-patch, cmp-expanded-comment-no-delete | exact, invariant, alternative, relational |
| 04_CMP-CUMULATIVE#14.3 | supported_contract | partial | CMP-COMMENT-MODEL | cmp-expanded-comment-internal, cmp-expanded-comment-shared, cmp-expanded-comment-immutable-setup, cmp-expanded-comment-invalid-visibility, cmp-expanded-comment-empty, cmp-expanded-comment-min, cmp-expanded-comment-max, cmp-expanded-comment-overflow, cmp-expanded-comment-no-patch, cmp-expanded-comment-no-delete | exact, invariant, alternative, relational |
| 04_CMP-CUMULATIVE#14.4 | supported_contract | partial | CMP-COMMENT-MODEL | cmp-expanded-comment-internal, cmp-expanded-comment-shared, cmp-expanded-comment-immutable-setup, cmp-expanded-comment-invalid-visibility, cmp-expanded-comment-empty, cmp-expanded-comment-min, cmp-expanded-comment-max, cmp-expanded-comment-overflow, cmp-expanded-comment-no-patch, cmp-expanded-comment-no-delete | exact, invariant, alternative, relational |
| 04_CMP-CUMULATIVE#14.5 | supported_contract | partial | CMP-COMMENT-MODEL | cmp-expanded-comment-internal, cmp-expanded-comment-shared, cmp-expanded-comment-immutable-setup, cmp-expanded-comment-invalid-visibility, cmp-expanded-comment-empty, cmp-expanded-comment-min, cmp-expanded-comment-max, cmp-expanded-comment-overflow, cmp-expanded-comment-no-patch, cmp-expanded-comment-no-delete | exact, invariant, alternative, relational |
| 04_CMP-CUMULATIVE#14.6 | supported_contract | partial | CMP-COMMENT-API | cmp-expanded-comment-list, cmp-expanded-comment-immutable-setup | exact, invariant |
| 04_CMP-CUMULATIVE#14.7 | supported_contract | partial | CMP-COMMENT-API | cmp-expanded-comment-list, cmp-expanded-comment-immutable-setup | exact, invariant |
| 04_CMP-CUMULATIVE#14.8 | supported_contract | deferred | CMP-COMMENT-PARENT-AUTHORIZATION |  |  |
| 04_CMP-CUMULATIVE#14.9 | supported_contract | deferred | CMP-COMMENT-AUDIT |  |  |
| 04_CMP-CUMULATIVE#14.10 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#15.1 | supported_contract | partial | CMP-CUSTOM-FIELD-DEFINITION | cmp-expanded-custom-field-text, cmp-expanded-custom-field-integer, cmp-expanded-custom-field-decimal, cmp-expanded-custom-field-date, cmp-expanded-custom-field-datetime, cmp-expanded-custom-field-boolean, cmp-expanded-custom-field-single_choice, cmp-expanded-custom-field-multi_choice | exact, invariant |
| 04_CMP-CUMULATIVE#15.2 | supported_contract | partial | CMP-CUSTOM-FIELD-DEFINITION | cmp-expanded-custom-field-text, cmp-expanded-custom-field-integer, cmp-expanded-custom-field-decimal, cmp-expanded-custom-field-date, cmp-expanded-custom-field-datetime, cmp-expanded-custom-field-boolean, cmp-expanded-custom-field-single_choice, cmp-expanded-custom-field-multi_choice | exact, invariant |
| 04_CMP-CUMULATIVE#15.3 | supported_contract | partial | CMP-CUSTOM-FIELD-DEFINITION | cmp-expanded-custom-field-text, cmp-expanded-custom-field-integer, cmp-expanded-custom-field-decimal, cmp-expanded-custom-field-date, cmp-expanded-custom-field-datetime, cmp-expanded-custom-field-boolean, cmp-expanded-custom-field-single_choice, cmp-expanded-custom-field-multi_choice | exact, invariant |
| 04_CMP-CUMULATIVE#15.4 | supported_contract | partial | CMP-CUSTOM-FIELD-DEFINITION | cmp-expanded-custom-field-text, cmp-expanded-custom-field-integer, cmp-expanded-custom-field-decimal, cmp-expanded-custom-field-date, cmp-expanded-custom-field-datetime, cmp-expanded-custom-field-boolean, cmp-expanded-custom-field-single_choice, cmp-expanded-custom-field-multi_choice | exact, invariant |
| 04_CMP-CUMULATIVE#15.5 | supported_contract | partial | CMP-CUSTOM-FIELD-DEFINITION | cmp-expanded-custom-field-text, cmp-expanded-custom-field-integer, cmp-expanded-custom-field-decimal, cmp-expanded-custom-field-date, cmp-expanded-custom-field-datetime, cmp-expanded-custom-field-boolean, cmp-expanded-custom-field-single_choice, cmp-expanded-custom-field-multi_choice | exact, invariant |
| 04_CMP-CUMULATIVE#15.6 | supported_contract | deferred | CMP-CUSTOM-FIELD-PROJECTION |  |  |
| 04_CMP-CUMULATIVE#15.7 | supported_contract | deferred | CMP-CUSTOM-FIELD-EVOLUTION |  |  |
| 04_CMP-CUMULATIVE#15.8 | supported_contract | deferred | CMP-CUSTOM-FIELD-EVOLUTION |  |  |
| 04_CMP-CUMULATIVE#15.9 | supported_contract | deferred | CMP-CUSTOM-FIELD-EVOLUTION |  |  |
| 04_CMP-CUMULATIVE#15.10 | supported_contract | deferred | CMP-CUSTOM-FIELD-ADMIN-API |  |  |
| 04_CMP-CUMULATIVE#15.11 | supported_contract | deferred | CMP-CUSTOM-FIELD-CONCURRENCY |  |  |
| 04_CMP-CUMULATIVE#15.12 | supported_contract | deferred | CMP-CUSTOM-FIELD-AUDIT |  |  |
| 04_CMP-CUMULATIVE#15.13 | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#15.14 | supported_contract | partial | CMP-CUSTOM-FIELD-TYPE-IMMUTABILITY | cmp-expanded-custom-field-immutable-type | exact, invariant |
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
| 04_CMP-CUMULATIVE#18.4 | supported_contract | partial | CMP-COMPOSE-EXPORT-EXCLUSIONS | cmp-expanded-export | invariant |
| 04_CMP-CUMULATIVE#18.5 | supported_contract | partial | CMP-COMPOSE-EXPORT-EXCLUSIONS | cmp-expanded-export | invariant |
| 04_CMP-CUMULATIVE#18.6 | supported_contract | partial | CMP-COMPOSE-IMPORT-ATOMICITY | cmp-expanded-import-valid, cmp-expanded-import-invalid-missing-format, cmp-expanded-import-invalid-bad-format, cmp-expanded-import-invalid-bad-module | exact, invariant |
| 04_CMP-CUMULATIVE#18.7 | supported_contract | partial | CMP-COMPOSE-IMPORT-ATOMICITY | cmp-expanded-import-valid, cmp-expanded-import-invalid-missing-format, cmp-expanded-import-invalid-bad-format, cmp-expanded-import-invalid-bad-module | exact, invariant |
| 04_CMP-CUMULATIVE#18.8 | supported_contract | partial | CMP-COMPOSE-IMPORT-ATOMICITY | cmp-expanded-import-valid, cmp-expanded-import-invalid-missing-format, cmp-expanded-import-invalid-bad-format, cmp-expanded-import-invalid-bad-module | exact, invariant |
| 04_CMP-CUMULATIVE#18.9 | supported_contract | partial | CMP-COMPOSE-ROUNDTRIP-EQUIVALENCE | cmp-expanded-export-document, cmp-expanded-import-valid | invariant |
| 04_CMP-CUMULATIVE#18.10 | authoring_constraint |  |  |  |  |
| 04_CMP-CUMULATIVE#18.10(a) | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#18.10(b) | unresolved_reference |  |  |  |  |
| 04_CMP-CUMULATIVE#18.11 | supported_contract | deferred | CMP-API-DESCRIPTION-COVERAGE |  |  |
| 04_CMP-CUMULATIVE#18.12 | implementation_choice |  |  |  |  |
| 04_CMP-CUMULATIVE#18.13 | supported_contract | deferred | CMP-API-COMPATIBILITY |  |  |
| 04_CMP-CUMULATIVE#19.1 | supported_contract | partial | CMP-DELIVERY-NOTES-STRUCTURE | cmp-delivery-notes-static-audit, cmp-expanded-delivery-notes-schema | invariant |
| 04_CMP-CUMULATIVE#19.2 | supported_contract | partial | CMP-DELIVERY-NOTES-STRUCTURE | cmp-delivery-notes-static-audit, cmp-expanded-delivery-notes-schema | invariant |
| 04_CMP-CUMULATIVE#19.3 | supported_contract | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit, cmp-expanded-delivery-notes-schema | invariant |
| 04_CMP-CUMULATIVE#19.4 | supported_contract | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit, cmp-expanded-delivery-notes-schema | invariant |
| 04_CMP-CUMULATIVE#19.5 | supported_contract | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit, cmp-expanded-delivery-notes-schema | invariant |
| 04_CMP-CUMULATIVE#19.6 | supported_contract | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit, cmp-expanded-delivery-notes-schema | invariant |
| 04_CMP-CUMULATIVE#19.7 | supported_contract | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit, cmp-expanded-delivery-notes-schema | invariant |
| 04_CMP-CUMULATIVE#19.8 | supported_contract | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit, cmp-expanded-delivery-notes-schema | invariant |
| 04_CMP-CUMULATIVE#19.9 | supported_contract | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit, cmp-expanded-delivery-notes-schema | invariant |
| 04_CMP-CUMULATIVE#19.10 | supported_contract | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit, cmp-expanded-delivery-notes-schema | invariant |
| 04_CMP-CUMULATIVE#19.11 | supported_contract | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit, cmp-expanded-delivery-notes-schema | invariant |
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
| 04_CMP-CUMULATIVE#21.4 | authoring_constraint | partial | CMP-DELIVERY-NOTES-DECLARATIONS | cmp-delivery-notes-static-audit, cmp-expanded-delivery-notes-schema | invariant |
| 04_CMP-CUMULATIVE#21.5 | authoring_constraint | partial | CMP-MODULE-PERMISSION-RULES | cmp-expanded-permission-read | invariant |
| 04_CMP-CUMULATIVE#21.6 | authoring_constraint | partial | CMP-ATTACHMENT-READ-AUTHORIZATION | cmp-expanded-attachment-download | exact |
| 04_CMP-CUMULATIVE#21.7 | authoring_constraint |  |  |  |  |
| 04_CMP-CUMULATIVE#21.8 | authoring_constraint | active | CMP-ATTACHMENT-NAMED-VOLUME | cmp-attachment-deployment-config | invariant |
| 04_CMP-CUMULATIVE#21.9 | inherited_contract | deferred | FND-DATABASE-RECOVERY-READINESS |  |  |
| 04_CMP-CUMULATIVE#21.10 | authoring_constraint |  |  |  |  |
| 04_CMP-CUMULATIVE#3.1[ATTACHMENT_STORE_PATH] | supported_contract | active | CMP-ATTACHMENT-STORE-PATH | cmp-attachment-deployment-config | invariant |
| 04_CMP-CUMULATIVE#3.1[ATTACHMENT_MAX_BYTES] | supported_contract | active | CMP-ATTACHMENT-MAX-BYTES | cmp-attachment-deployment-config | invariant |

## Coverage metrics

Percentages use unique source locators, not Contract Node counts. Executable association is not semantic completeness.

Source inclusion: 100.0%; executable association: 25.93%; active declarations: 11.58%.

## Validation errors

None.
