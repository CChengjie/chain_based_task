# DATA evaluator case 清单

当前134个case，1002个原子断言。判断方式、精确期望、source定位见同名JSON；以下逐case概览。完整覆盖不能由case关联数量推导。

| Case | 断言数 | 判断方式 | 外部夹具 |
|---|---:|---|---|
| base-delivered-image | 4 | invariant | isolated runtime / case-defined fixture |
| base-compose-binding | 24 | exact, invariant | isolated runtime / case-defined fixture |
| base-initial-health | 5 | exact, invariant | isolated runtime / case-defined fixture |
| base-healthy-secrecy | 2 | invariant | isolated runtime / case-defined fixture |
| prod-initial-help-provisioning | 16 | exact, invariant | isolated runtime / case-defined fixture |
| prod-help-response | 56 | exact, invariant | isolated runtime / case-defined fixture |
| prod-unknown-help | 2 | exact | isolated runtime / case-defined fixture |
| prod-vocabularies | 14 | exact, invariant | isolated runtime / case-defined fixture |
| prod-language-preferences | 27 | exact, invariant | isolated runtime / case-defined fixture |
| prod-language-selection | 63 | exact, invariant | isolated runtime / case-defined fixture |
| prod-missing-language | 2 | exact | isolated runtime / case-defined fixture |
| prod-unsupported-language | 2 | exact | isolated runtime / case-defined fixture |
| prod-help-application-restart | 0 |  | isolated runtime / case-defined fixture |
| prod-help-after-restart | 16 | exact, relational | isolated runtime / case-defined fixture |
| prod-help-container-recreation | 0 |  | isolated runtime / case-defined fixture |
| prod-help-after-recreation | 16 | exact, relational | isolated runtime / case-defined fixture |
| prod-delivery-notes | 11 | invariant | isolated runtime / case-defined fixture |
| base-existing-readiness | 1 | invariant | isolated runtime / case-defined fixture |
| ops-correlation | 18 | exact, invariant | isolated runtime / case-defined fixture |
| ops-completion-log | 7 | invariant, relational | isolated runtime / case-defined fixture |
| ops-ordinary-log-secrecy | 1 | invariant | isolated runtime / case-defined fixture |
| ops-metrics-authentication | 12 | exact, invariant | isolated runtime / case-defined fixture |
| ops-request-counter | 5 | invariant, relational | isolated runtime / case-defined fixture |
| ops-metrics-route-labels | 7 | invariant | isolated runtime / case-defined fixture |
| ops-metrics-secrecy | 6 | invariant | isolated runtime / case-defined fixture |
| base-only-active-config | 1 | invariant | isolated runtime / case-defined fixture |
| base-api-errors | 10 | exact, invariant | isolated runtime / case-defined fixture |
| base-database-down | 7 | exact, invariant | isolated runtime / case-defined fixture |
| base-database-up | 1 | invariant | isolated runtime / case-defined fixture |
| ops-ordinary-log-secrecy-final | 9 | invariant | isolated runtime / case-defined fixture |
| base-invalid-app_base_url | 10 | invariant | isolated runtime / case-defined fixture |
| base-invalid-http_addr | 10 | invariant | isolated runtime / case-defined fixture |
| base-invalid-database_url | 10 | invariant | isolated runtime / case-defined fixture |
| base-invalid-log_level | 10 | invariant | isolated runtime / case-defined fixture |
| base-invalid-http_metrics | 10 | invariant | isolated runtime / case-defined fixture |
| base-invalid-http_metrics_name | 9 | invariant | isolated runtime / case-defined fixture |
| base-invalid-http_metrics_username | 9 | invariant | isolated runtime / case-defined fixture |
| base-invalid-http_metrics_password | 9 | invariant | isolated runtime / case-defined fixture |
| base-alternate-listen | 3 | invariant | isolated runtime / case-defined fixture |
| base-version-a | 2 | invariant | isolated runtime / case-defined fixture |
| base-version-b | 1 | invariant | isolated runtime / case-defined fixture |
| ops-shutdown-final | 2 | invariant | isolated runtime / case-defined fixture |
| core-baseline-health | 4 | exact | isolated runtime / case-defined fixture |
| core-delivery-structure | 4 | invariant | isolated runtime / case-defined fixture |
| core-error-and-log-boundaries | 4 | invariant | isolated runtime / case-defined fixture |
| core-metrics-boundaries | 2 | exact, invariant | isolated runtime / case-defined fixture |
| core-invalid-session_secret | 6 | invariant | isolated runtime / case-defined fixture |
| core-invalid-http_metrics | 6 | invariant | isolated runtime / case-defined fixture |
| core-invalid-mail_sender | 6 | invariant | isolated runtime / case-defined fixture |
| core-invalid-oidc_issuer_url | 6 | invariant | isolated runtime / case-defined fixture |
| comm-language-en | 5 | exact, invariant | isolated runtime / case-defined fixture |
| comm-language-es | 5 | exact, invariant | isolated runtime / case-defined fixture |
| comm-language-vi | 5 | exact, invariant | isolated runtime / case-defined fixture |
| comm-language-invalid-missing | 3 | exact, invariant | isolated runtime / case-defined fixture |
| comm-language-invalid-unsupported | 3 | exact, invariant | isolated runtime / case-defined fixture |
| comm-language-invalid-lowercase | 3 | exact, invariant | isolated runtime / case-defined fixture |
| comm-public-unknown | 2 | exact, invariant | isolated runtime / case-defined fixture |
| comm-public-unpublished-home | 2 | exact, invariant | isolated runtime / case-defined fixture |
| comm-public-unpublished-service_catalogue | 2 | exact, invariant | isolated runtime / case-defined fixture |
| comm-public-unpublished-help | 2 | exact, invariant | isolated runtime / case-defined fixture |
| comm-public-unpublished-footer | 2 | exact, invariant | isolated runtime / case-defined fixture |
| comm-public-unpublished-terms | 2 | exact, invariant | isolated runtime / case-defined fixture |
| comm-public-unpublished-brand | 2 | exact, invariant | isolated runtime / case-defined fixture |
| identity-public-registration | 2 | exact | isolated runtime / case-defined fixture |
| identity-registration-field-validation | 45 | exact, invariant | isolated runtime / case-defined fixture |
| identity-password-policy | 31 | exact, invariant | isolated runtime / case-defined fixture |
| identity-public-session-projection | 3 | exact | isolated runtime / case-defined fixture |
| identity-public-sign-in-rejection | 4 | exact, invariant | isolated runtime / case-defined fixture |
| identity-protected-operations-no-authentication | 78 | exact, invariant | isolated runtime / case-defined fixture |
| identity-public-password-reset-request | 2 | exact | isolated runtime / case-defined fixture |
| identity-password-reset-unrecognized-token | 2 | exact, invariant | isolated runtime / case-defined fixture |
| identity-account-link-unrecognized-token | 8 | exact, invariant | isolated runtime / case-defined fixture |
| delivery-notes | 10 | invariant | isolated runtime / case-defined fixture |
| core-invalid-app-base-url | 6 | invariant | isolated runtime / case-defined fixture |
| core-invalid-http-addr | 6 | invariant | isolated runtime / case-defined fixture |
| core-invalid-database-url | 6 | invariant | isolated runtime / case-defined fixture |
| core-invalid-log-level | 6 | invariant | isolated runtime / case-defined fixture |
| core-invalid-http-metrics-name | 5 | invariant | isolated runtime / case-defined fixture |
| core-invalid-http-metrics-username | 5 | invariant | isolated runtime / case-defined fixture |
| core-invalid-http-metrics-password | 5 | invariant | isolated runtime / case-defined fixture |
| core-invalid-seed-staff-password | 5 | invariant | isolated runtime / case-defined fixture |
| core-invalid-mail-smtp-addr | 6 | invariant | isolated runtime / case-defined fixture |
| core-invalid-mail-smtp-username | 5 | invariant | isolated runtime / case-defined fixture |
| core-invalid-mail-smtp-password | 5 | invariant | isolated runtime / case-defined fixture |
| core-invalid-oidc-client-id | 5 | invariant | isolated runtime / case-defined fixture |
| core-invalid-oidc-client-secret | 5 | invariant | isolated runtime / case-defined fixture |
| core-invalid-saml-metadata-url | 6 | invariant | isolated runtime / case-defined fixture |
| core-invalid-saml-entity-id | 5 | invariant | isolated runtime / case-defined fixture |
| control-evaluation-package | 1 | invariant | isolated runtime / case-defined fixture |
| inherited-regression-smoke | 3 | invariant | isolated runtime / case-defined fixture |
| data-delivery-and-health | 1 | invariant | isolated runtime / case-defined fixture |
| data-served-roots | 9 | exact, invariant | isolated runtime / case-defined fixture |
| data-unserved-roots | 10 | exact | isolated runtime / case-defined fixture |
| data-api-documentation | 3 | exact, invariant | isolated runtime / case-defined fixture |
| sys-public-language-selection | 63 | exact, invariant | isolated runtime / case-defined fixture |
| data-startup-configuration-variants | 33 | exact, invariant | isolated runtime / case-defined fixture |
| data-signed-sink-lifecycle | 10 | exact, relational | isolated runtime / case-defined fixture |
| data-oauth-export-basic | 11 | exact, invariant | identity-provider-issued bearer token |
| data-provision-4-17-route-boundary | 3 | exact, invariant | isolated runtime / case-defined fixture |
| data-provision-9-10-route-boundary | 3 | exact, invariant | isolated runtime / case-defined fixture |
| data-provision-14-9-route-boundary | 3 | exact, invariant | isolated runtime / case-defined fixture |
| data-provision-14-10-route-boundary | 3 | exact, invariant | isolated runtime / case-defined fixture |
| data-expanded-protected-00 | 3 | exact, invariant | isolated runtime / case-defined fixture |
| data-expanded-protected-01 | 3 | exact, invariant | isolated runtime / case-defined fixture |
| data-expanded-protected-02 | 3 | exact, invariant | isolated runtime / case-defined fixture |
| data-expanded-protected-03 | 3 | exact, invariant | isolated runtime / case-defined fixture |
| data-expanded-protected-04 | 3 | exact, invariant | isolated runtime / case-defined fixture |
| data-expanded-protected-05 | 3 | exact, invariant | isolated runtime / case-defined fixture |
| data-expanded-protected-06 | 3 | exact, invariant | isolated runtime / case-defined fixture |
| data-expanded-protected-07 | 3 | exact, invariant | isolated runtime / case-defined fixture |
| data-expanded-protected-08 | 3 | exact, invariant | isolated runtime / case-defined fixture |
| data-expanded-protected-09 | 3 | exact, invariant | isolated runtime / case-defined fixture |
| data-expanded-sink-invalid | 2 | exact | isolated runtime / case-defined fixture |
| data-expanded-sink-expired | 2 | exact | isolated runtime / case-defined fixture |
| data-expanded-sink-future | 2 | exact | isolated runtime / case-defined fixture |
| data-expanded-sink-tampered | 2 | exact | isolated runtime / case-defined fixture |
| data-expanded-sink-near-past | 2 | exact | isolated runtime / case-defined fixture |
| data-expanded-sink-near-future | 2 | exact | isolated runtime / case-defined fixture |
| data-expanded-sink-missing | 2 | exact | isolated runtime / case-defined fixture |
| data-expanded-sink-missing-signature | 2 | exact | isolated runtime / case-defined fixture |
| data-expanded-sink-invalid-hex | 2 | exact | isolated runtime / case-defined fixture |
| data-expanded-sink-missing-timestamp | 2 | exact | isolated runtime / case-defined fixture |
| data-expanded-docs-stability | 2 | exact, relational | isolated runtime / case-defined fixture |
| data-expanded-docs-operation-00 | 2 | invariant | isolated runtime / case-defined fixture |
| data-expanded-docs-operation-01 | 2 | invariant | isolated runtime / case-defined fixture |
| data-expanded-docs-operation-02 | 2 | invariant | isolated runtime / case-defined fixture |
| data-expanded-docs-operation-03 | 2 | invariant | isolated runtime / case-defined fixture |
| data-expanded-docs-operation-04 | 2 | invariant | isolated runtime / case-defined fixture |
| data-expanded-docs-operation-05 | 2 | invariant | isolated runtime / case-defined fixture |
| data-expanded-docs-operation-06 | 2 | invariant | isolated runtime / case-defined fixture |
| data-expanded-docs-operation-07 | 2 | invariant | isolated runtime / case-defined fixture |
| data-expanded-docs-operation-08 | 2 | invariant | isolated runtime / case-defined fixture |
| data-expanded-docs-operation-09 | 2 | invariant | isolated runtime / case-defined fixture |
| data-expanded-delivery-declaration | 2 | exact | isolated runtime / case-defined fixture |
