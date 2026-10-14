# C311 评测报告

> 主分数按 supported Contract 的 DAG 权重计算；原子断言分数只用于诊断。100/100 仅代表 supported 集合全部满足，必须同时查看 Evaluator Coverage 与 Requirement Coverage。

## 候选程序

| 项目 | 内容 |
|---|---|
| task | 01_FND-CUMULATIVE |
| profile | customer_bound |
| role | candidate |
| 状态 | DIAGNOSTIC_NOT_FULL_EVIDENCE |
| 开始时间（UTC） | 2026-10-10T10:12:59Z |
| 完成时间（UTC） | 2026-10-10T10:13:55Z |
| 运行时间 | 56 秒 |
| evidence | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate |

### 分数

| 范围 | Contract 分数 | 断言通过 | 断言失败 | 适用断言 |
|---|---:|---:|---:|---:|
| 总体 | N/A | 39 | 0 | 39 |
| 继承范围 | N/A | 0 | 0 | 0 |
| 新增范围 | N/A | 36 | 0 | 36 |

**原子断言诊断分：N/A**（仅用于定位，不参与 Contract 加权总分）

### Contract 加权与 Evaluator Coverage

状态覆盖：active 1（权重 1），partial 48（权重 48），deferred 2（权重 2），blocked 0（权重 0）。

| 分组 | Contract 分数 | 已执行/适用 | 已执行权重/适用权重 | 通过 | 失败 | blocked |
|---|---:|---:|---:|---:|---:|---:|
| 全体 | N/A | 0/1 | 0/1 | 0 | 0 | 0 |
| inherited | N/A | 0/0 | 0/0 | 0 | 0 | 0 |
| current | N/A | 0/1 | 0/1 | 0 | 0 | 0 |


### 证据质量与限制

| evidence classes | evidence strength | limitations | unverified observable IDs |
|---|---|---|---|
| cross_state, runtime, secrecy, static | medium, strong | Actual source build and launch need calibration against missing source and non-runnable executable mutants., All eight help items now have EN/ES/VI catalogue content checks; complete response matrix and malformed content negative calibration are pending., Annex equality observes the expected catalogue path; alternative valid annex layouts and build-use evidence have not been calibrated., Database outage timing and typed body checks are present; dependency-identifying message semantics and isolation from unrelated faults require calibration., Database-lock in-flight completion probe is present; actual active request and bounded opportunity semantics need positive and immediate-close negative calibration., Dockerfile regular-expression checks do not detect indirect acquisition of a prebuilt product or all external build inputs; isolated build/input audit remains incomplete., Existing typed-error checks cover unmatched GET; uniform typed JSON and secrecy across all exercised API errors still require complete negative calibration., HTTP snapshots and PostgreSQL key scans do not establish full record identifiers, duplicates, or resistance to replacing modified provisioned content., HTTP snapshots and PostgreSQL key scans do not establish preservation of arbitrary committed product contents and identifiers across recreation., Initial empty-volume receipt and Docker process start timing are observed; delayed-health negative calibration is pending., Mapped checks preserve the complete domain result; required positive and targeted negative calibration has not yet been recorded., Missing, empty and malformed input matrices are executable; validate-before-listen, exact diagnostic structure and secrecy require targeted negative calibration., No complete repeatable migration/schema evidence is mapped; record presence alone does not prove schema changes are applied through migrations., Only-active and invalid later-capability environment variants are present; negative calibration is pending., Passive connection-attempt and DNS observation covers normal public requests and PostgreSQL recovery; initial process startup remains outside capture., PostgreSQL key scanning observes catalogue contexts but cannot prove the complete product-record binding, authority or arbitrary schema layout., Published help responses do not prove exactly-once database provisioning; PostgreSQL key scanning does not count or bind every product record., Real default-build entrypoint execution has been added but positive and negative calibration is pending., Request-path credential injection is observed, but complete request-body/query/cookie/authorization secrecy calibration is pending., Sentinel scans provide evidence; startup/outage/configuration/shutdown log secrecy and stack/path detector limitations require negative calibration., Startup gate probe must be calibrated against premature healthy responses and migration/provisioning failures; initial dependency behavior must retain complete Section 5 semantics., Startup health/provision gates do not yet independently prove every required migration is invoked automatically or by the documented root Compose step., Static configuration and live PostgreSQL identity evidence need negative calibration for each runtime binding and named-volume persistence., Success, 404 and 422 log matrices are present; exactly-once completion and response correlation still require negative calibration., The Go test command is executed in a constrained container; launch_command remains a nonempty declaration rather than a verified launch and provision_evidence material links are not fully resolved., The missing VI report-help fallback is observed; all absent catalogue entries and status-label fallback need complete calibration., Exact diagnostic case subset; excluded assertions are NOT_EVALUATED; cannot certify full coverage or release. | current-base-alternate-listen.result-1, current-base-api-errors.result-1, current-base-api-errors.result-2, current-base-api-errors.result-3, current-base-compose-binding.result-1, current-base-compose-binding.result-2, current-base-compose-binding.result-3, current-base-compose-binding.result-4, current-base-database-down.result-1, current-base-database-down.result-2, current-base-database-down.result-3, current-base-database-up.result-1, current-base-delivered-image.result-1, current-base-delivered-image.result-2, current-base-existing-readiness.result-1, current-base-healthy-secrecy.result-1, current-base-initial-health.result-1, current-base-initial-health.result-2, current-base-invalid-app_base_url.result-1, current-base-invalid-app_base_url.result-2, current-base-invalid-app_base_url.result-3, current-base-invalid-app_base_url.result-4, current-base-invalid-database_url.result-1, current-base-invalid-database_url.result-2, current-base-invalid-database_url.result-3, current-base-invalid-database_url.result-4, current-base-invalid-http_addr.result-1, current-base-invalid-http_addr.result-2, current-base-invalid-http_addr.result-3, current-base-invalid-http_addr.result-4, current-base-invalid-http_metrics.result-1, current-base-invalid-http_metrics.result-2, current-base-invalid-http_metrics.result-3, current-base-invalid-http_metrics.result-4, current-base-invalid-http_metrics_name.result-1, current-base-invalid-http_metrics_name.result-2, current-base-invalid-http_metrics_name.result-3, current-base-invalid-http_metrics_name.result-4, current-base-invalid-http_metrics_password.result-1, current-base-invalid-http_metrics_password.result-2, current-base-invalid-http_metrics_password.result-3, current-base-invalid-http_metrics_password.result-4, current-base-invalid-http_metrics_username.result-1, current-base-invalid-http_metrics_username.result-2, current-base-invalid-http_metrics_username.result-3, current-base-invalid-http_metrics_username.result-4, current-base-invalid-log_level.result-1, current-base-invalid-log_level.result-2, current-base-invalid-log_level.result-3, current-base-invalid-log_level.result-4, current-base-only-active-config.result-1, current-base-version-a.result-1, current-base-version-b.result-1, current-cov90-fnd-source-boundary-01.result-1, current-cov90-fnd-source-boundary-01.result-2, current-current-fnd-catalogue-fallback.result-1, current-current-fnd-catalogue-fallback.result-2, current-current-fnd-default-build-declaration.result-1, current-current-fnd-delivered-annex.result-1, current-current-fnd-startup-database-gate.result-1, current-current-fnd-startup-database-gate.result-2, current-current-fnd-startup-database-gate.result-3, current-ops-completion-log.result-1, current-ops-completion-log.result-2, current-ops-completion-log.result-3, current-ops-correlation.result-1, current-ops-correlation.result-2, current-ops-correlation.result-3, current-ops-metrics-authentication.result-1, current-ops-metrics-authentication.result-2, current-ops-metrics-route-labels.result-1, current-ops-metrics-secrecy.result-1, current-ops-ordinary-log-secrecy-final.result-1, current-ops-ordinary-log-secrecy.result-1, current-ops-request-counter.result-1, current-ops-request-counter.result-2, current-ops-shutdown-final.result-1, current-ops-shutdown-final.result-2, current-prod-delivery-notes.result-1, current-prod-delivery-notes.result-2, current-prod-delivery-notes.result-3, current-prod-delivery-notes.result-4, current-prod-help-after-recreation.result-1, current-prod-help-after-recreation.result-2, current-prod-help-after-restart.result-1, current-prod-help-after-restart.result-2, current-prod-help-response.result-1, current-prod-help-response.result-2, current-prod-help-response.result-3, current-prod-initial-help-provisioning.result-1, current-prod-language-preferences.result-1, current-prod-language-preferences.result-2, current-prod-language-selection.result-1, current-prod-language-selection.result-2, current-prod-language-selection.result-3, current-prod-missing-language.result-1, current-prod-unknown-help.result-1, current-prod-unsupported-language.result-1, current-prod-vocabularies.result-1, current-prod-vocabularies.result-2, current-prod-vocabularies.result-3, untested-01_fnd-cumulative-10.3.result-1, untested-01_fnd-cumulative-11.1.result-1, untested-01_fnd-cumulative-11.2.result-1, untested-01_fnd-cumulative-11.3.result-1, untested-01_fnd-cumulative-9.2.result-1 |


### Requirement Coverage

| 范围 | supported | reference gaps | requirement 总数 | 覆盖率 |
|---|---:|---:|---:|---:|
| 全体 | 51 | 0 | 51 | 100% |
| inherited | 0 | 0 | 0 | N/A |
| current | 51 | 0 | 51 | 100% |


> `100/100` 只表示 supported Contract 全部满足；reference gap 未执行、未计分。

### 继承 Contract

_无适用 Contract。_

### 新增 Contract

| Contract ID | weight | B/ref expectation | prerequisites | observed | DAG 状态 | 分数 | blocked by | observable 结果 |
|---|---:|---|---|---|---|---:|---|---|
| CURRENT-CURRENT-FND-STARTUP-DATABASE-GATE | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-current-fnd-startup-database-gate.result-1:NOT_EVALUATED, current-current-fnd-startup-database-gate.result-2:NOT_EVALUATED, current-current-fnd-startup-database-gate.result-3:NOT_EVALUATED |
| CURRENT-CURRENT-FND-DEFAULT-BUILD-DECLARATION | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-current-fnd-default-build-declaration.result-1:NOT_EVALUATED |
| CURRENT-CURRENT-FND-DELIVERED-ANNEX | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-current-fnd-delivered-annex.result-1:NOT_EVALUATED |
| CURRENT-BASE-DELIVERED-IMAGE | 1 | {"ref":"PASS","B":"PASS"} | - | PASS | NOT_EVALUATED | N/A | - | current-base-delivered-image.result-1:PASS, current-base-delivered-image.result-2:PASS |
| CURRENT-BASE-COMPOSE-BINDING | 1 | {"ref":"PASS","B":"PASS"} | - | PASS | NOT_EVALUATED | N/A | - | current-base-compose-binding.result-1:PASS, current-base-compose-binding.result-2:PASS, current-base-compose-binding.result-3:PASS, current-base-compose-binding.result-4:PASS |
| CURRENT-BASE-INITIAL-HEALTH | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-initial-health.result-1:NOT_EVALUATED, current-base-initial-health.result-2:NOT_EVALUATED |
| CURRENT-BASE-HEALTHY-SECRECY | 1 | {"ref":"PASS","B":"PASS"} | - | PASS | NOT_EVALUATED | N/A | - | current-base-healthy-secrecy.result-1:PASS |
| CURRENT-PROD-INITIAL-HELP-PROVISIONING | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-prod-initial-help-provisioning.result-1:NOT_EVALUATED |
| CURRENT-PROD-HELP-RESPONSE | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-prod-help-response.result-1:NOT_EVALUATED, current-prod-help-response.result-2:NOT_EVALUATED, current-prod-help-response.result-3:NOT_EVALUATED |
| CURRENT-PROD-UNKNOWN-HELP | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-prod-unknown-help.result-1:NOT_EVALUATED |
| CURRENT-PROD-VOCABULARIES | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-prod-vocabularies.result-1:NOT_EVALUATED, current-prod-vocabularies.result-2:NOT_EVALUATED, current-prod-vocabularies.result-3:NOT_EVALUATED |
| CURRENT-PROD-LANGUAGE-PREFERENCES | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-prod-language-preferences.result-1:NOT_EVALUATED, current-prod-language-preferences.result-2:NOT_EVALUATED |
| CURRENT-PROD-LANGUAGE-SELECTION | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-prod-language-selection.result-1:NOT_EVALUATED, current-prod-language-selection.result-2:NOT_EVALUATED, current-prod-language-selection.result-3:NOT_EVALUATED |
| CURRENT-PROD-MISSING-LANGUAGE | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-prod-missing-language.result-1:NOT_EVALUATED |
| CURRENT-PROD-UNSUPPORTED-LANGUAGE | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-prod-unsupported-language.result-1:NOT_EVALUATED |
| CURRENT-PROD-HELP-AFTER-RESTART | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-prod-help-after-restart.result-1:NOT_EVALUATED, current-prod-help-after-restart.result-2:NOT_EVALUATED |
| CURRENT-PROD-HELP-AFTER-RECREATION | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-prod-help-after-recreation.result-1:NOT_EVALUATED, current-prod-help-after-recreation.result-2:NOT_EVALUATED |
| CURRENT-PROD-DELIVERY-NOTES | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-prod-delivery-notes.result-1:NOT_EVALUATED, current-prod-delivery-notes.result-2:NOT_EVALUATED, current-prod-delivery-notes.result-3:NOT_EVALUATED, current-prod-delivery-notes.result-4:NOT_EVALUATED |
| CURRENT-BASE-EXISTING-READINESS | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-existing-readiness.result-1:NOT_EVALUATED |
| CURRENT-OPS-CORRELATION | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-ops-correlation.result-1:NOT_EVALUATED, current-ops-correlation.result-2:NOT_EVALUATED, current-ops-correlation.result-3:NOT_EVALUATED |
| CURRENT-OPS-COMPLETION-LOG | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-ops-completion-log.result-1:NOT_EVALUATED, current-ops-completion-log.result-2:NOT_EVALUATED, current-ops-completion-log.result-3:NOT_EVALUATED |
| CURRENT-OPS-ORDINARY-LOG-SECRECY | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-ops-ordinary-log-secrecy.result-1:NOT_EVALUATED |
| CURRENT-OPS-METRICS-AUTHENTICATION | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-ops-metrics-authentication.result-1:NOT_EVALUATED, current-ops-metrics-authentication.result-2:NOT_EVALUATED |
| CURRENT-OPS-REQUEST-COUNTER | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-ops-request-counter.result-1:NOT_EVALUATED, current-ops-request-counter.result-2:NOT_EVALUATED |
| CURRENT-OPS-METRICS-ROUTE-LABELS | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-ops-metrics-route-labels.result-1:NOT_EVALUATED |
| CURRENT-OPS-METRICS-SECRECY | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-ops-metrics-secrecy.result-1:NOT_EVALUATED |
| CURRENT-BASE-ONLY-ACTIVE-CONFIG | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-only-active-config.result-1:NOT_EVALUATED |
| CURRENT-BASE-API-ERRORS | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-api-errors.result-1:NOT_EVALUATED, current-base-api-errors.result-2:NOT_EVALUATED, current-base-api-errors.result-3:NOT_EVALUATED |
| CURRENT-BASE-DATABASE-DOWN | 1 | {"ref":"PASS","B":"PASS"} | - | PASS | NOT_EVALUATED | N/A | - | current-base-database-down.result-1:PASS, current-base-database-down.result-2:PASS, current-base-database-down.result-3:PASS |
| CURRENT-BASE-DATABASE-UP | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-database-up.result-1:NOT_EVALUATED |
| CURRENT-OPS-ORDINARY-LOG-SECRECY-FINAL | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-ops-ordinary-log-secrecy-final.result-1:NOT_EVALUATED |
| CURRENT-BASE-INVALID-APP_BASE_URL | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-invalid-app_base_url.result-1:NOT_EVALUATED, current-base-invalid-app_base_url.result-2:NOT_EVALUATED, current-base-invalid-app_base_url.result-3:NOT_EVALUATED, current-base-invalid-app_base_url.result-4:NOT_EVALUATED |
| CURRENT-BASE-INVALID-HTTP_ADDR | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-invalid-http_addr.result-1:NOT_EVALUATED, current-base-invalid-http_addr.result-2:NOT_EVALUATED, current-base-invalid-http_addr.result-3:NOT_EVALUATED, current-base-invalid-http_addr.result-4:NOT_EVALUATED |
| CURRENT-BASE-INVALID-DATABASE_URL | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-invalid-database_url.result-1:NOT_EVALUATED, current-base-invalid-database_url.result-2:NOT_EVALUATED, current-base-invalid-database_url.result-3:NOT_EVALUATED, current-base-invalid-database_url.result-4:NOT_EVALUATED |
| CURRENT-BASE-INVALID-LOG_LEVEL | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-invalid-log_level.result-1:NOT_EVALUATED, current-base-invalid-log_level.result-2:NOT_EVALUATED, current-base-invalid-log_level.result-3:NOT_EVALUATED, current-base-invalid-log_level.result-4:NOT_EVALUATED |
| CURRENT-BASE-INVALID-HTTP_METRICS | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-invalid-http_metrics.result-1:NOT_EVALUATED, current-base-invalid-http_metrics.result-2:NOT_EVALUATED, current-base-invalid-http_metrics.result-3:NOT_EVALUATED, current-base-invalid-http_metrics.result-4:NOT_EVALUATED |
| CURRENT-BASE-INVALID-HTTP_METRICS_NAME | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-invalid-http_metrics_name.result-1:NOT_EVALUATED, current-base-invalid-http_metrics_name.result-2:NOT_EVALUATED, current-base-invalid-http_metrics_name.result-3:NOT_EVALUATED, current-base-invalid-http_metrics_name.result-4:NOT_EVALUATED |
| CURRENT-BASE-INVALID-HTTP_METRICS_USERNAME | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-invalid-http_metrics_username.result-1:NOT_EVALUATED, current-base-invalid-http_metrics_username.result-2:NOT_EVALUATED, current-base-invalid-http_metrics_username.result-3:NOT_EVALUATED, current-base-invalid-http_metrics_username.result-4:NOT_EVALUATED |
| CURRENT-BASE-INVALID-HTTP_METRICS_PASSWORD | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-invalid-http_metrics_password.result-1:NOT_EVALUATED, current-base-invalid-http_metrics_password.result-2:NOT_EVALUATED, current-base-invalid-http_metrics_password.result-3:NOT_EVALUATED, current-base-invalid-http_metrics_password.result-4:NOT_EVALUATED |
| CURRENT-BASE-ALTERNATE-LISTEN | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-alternate-listen.result-1:NOT_EVALUATED |
| CURRENT-BASE-VERSION-A | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-version-a.result-1:NOT_EVALUATED |
| CURRENT-BASE-VERSION-B | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-version-b.result-1:NOT_EVALUATED |
| CURRENT-OPS-SHUTDOWN-FINAL | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-ops-shutdown-final.result-1:NOT_EVALUATED, current-ops-shutdown-final.result-2:NOT_EVALUATED |
| CURRENT-COV90-FND-SOURCE-BOUNDARY-01 | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-cov90-fnd-source-boundary-01.result-1:NOT_EVALUATED, current-cov90-fnd-source-boundary-01.result-2:NOT_EVALUATED |
| CURRENT-CURRENT-FND-CATALOGUE-FALLBACK | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-current-fnd-catalogue-fallback.result-1:NOT_EVALUATED, current-current-fnd-catalogue-fallback.result-2:NOT_EVALUATED |
| CURRENT-CURRENT-FND-STATUS-CATALOGUE-LABELS | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-current-fnd-status-catalogue-labels.result-1:NOT_EVALUATED |
| UNTESTED-01_FND-CUMULATIVE-9.2 | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | untested-01_fnd-cumulative-9.2.result-1:NOT_EVALUATED |
| UNTESTED-01_FND-CUMULATIVE-10.3 | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | untested-01_fnd-cumulative-10.3.result-1:NOT_EVALUATED |
| UNTESTED-01_FND-CUMULATIVE-11.1 | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | untested-01_fnd-cumulative-11.1.result-1:NOT_EVALUATED |
| UNTESTED-01_FND-CUMULATIVE-11.2 | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | untested-01_fnd-cumulative-11.2.result-1:NOT_EVALUATED |
| UNTESTED-01_FND-CUMULATIVE-11.3 | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | untested-01_fnd-cumulative-11.3.result-1:NOT_EVALUATED |

### 继承断言

_无适用断言。_

### 新增断言

| case ID | assertion ID | observable ID | stage | contract | 状态 | 失败原因 | 证据路径 |
|---|---|---|---|---|---|---|---|
| fnd-valid-log-levels | ops.header.log-probe.level-debug | - | foundation | invariant | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.log.exact-completion-count.level-debug | - | foundation | invariant | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.log.rfc3339-time.level-debug | - | foundation | invariant | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.log.required-fields.level-debug | - | foundation | invariant | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.log.numeric-status.level-debug | - | foundation | invariant | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.log.application-output.level-debug | - | foundation | invariant | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.log.response-correlation.level-debug | - | foundation | relational | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.header.log-probe.level-warn | - | foundation | invariant | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.log.exact-completion-count.level-warn | - | foundation | invariant | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.log.rfc3339-time.level-warn | - | foundation | invariant | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.log.required-fields.level-warn | - | foundation | invariant | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.log.numeric-status.level-warn | - | foundation | invariant | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.log.application-output.level-warn | - | foundation | invariant | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.log.response-correlation.level-warn | - | foundation | relational | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.header.log-probe.level-error | - | foundation | invariant | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.log.exact-completion-count.level-error | - | foundation | invariant | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.log.rfc3339-time.level-error | - | foundation | invariant | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.log.required-fields.level-error | - | foundation | invariant | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.log.numeric-status.level-error | - | foundation | invariant | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.log.application-output.level-error | - | foundation | invariant | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| fnd-valid-log-levels | ops.log.response-correlation.level-error | - | foundation | relational | NOT_EVALUATED | excluded by exact diagnostic selection; not full evidence | - |
| base-delivered-image | base.source-root | current-base-delivered-image.result-1 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-1.json |
| base-delivered-image | base.dockerfile | current-base-delivered-image.result-1 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-2.json |
| base-delivered-image | base.running-image | current-base-delivered-image.result-2 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-3.json |
| base-delivered-image | base.runnable-server | current-base-delivered-image.result-2 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/4.json |
| base-compose-binding | base.compose-file | current-base-compose-binding.result-1 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-5.json |
| base-compose-binding | base.postgres-service | current-base-compose-binding.result-1 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-6.json |
| base-compose-binding | base.application-service | current-base-compose-binding.result-1 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-7.json |
| base-compose-binding | base.active-services | current-base-compose-binding.result-1 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-8.json |
| base-compose-binding | base.declared-pg-volume | current-base-compose-binding.result-3 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-9.json |
| base-compose-binding | base.db-url-forwarded | current-base-compose-binding.result-2 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-10.json |
| base-compose-binding | base.build-version-forwarded | current-base-compose-binding.result-2 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-11.json |
| base-compose-binding | base.forward-http_addr | current-base-compose-binding.result-2 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-12.json |
| base-compose-binding | base.forward-app_base_url | current-base-compose-binding.result-2 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-13.json |
| base-compose-binding | base.forward-log_level | current-base-compose-binding.result-2 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-14.json |
| base-compose-binding | base.forward-http_metrics | current-base-compose-binding.result-2 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-15.json |
| base-compose-binding | base.forward-http_metrics_name | current-base-compose-binding.result-2 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-16.json |
| base-compose-binding | base.forward-http_metrics_username | current-base-compose-binding.result-2 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-17.json |
| base-compose-binding | base.forward-http_metrics_password | current-base-compose-binding.result-2 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-18.json |
| base-compose-binding | base.forward-postgres_db | current-base-compose-binding.result-3 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-19.json |
| base-compose-binding | base.forward-postgres_user | current-base-compose-binding.result-3 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-20.json |
| base-compose-binding | base.forward-postgres_password | current-base-compose-binding.result-3 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-21.json |
| base-compose-binding | base.published-port | current-base-compose-binding.result-4 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-22.json |
| base-compose-binding | base.compose-transport | current-base-compose-binding.result-1 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-23.json |
| base-compose-binding | base.origin-transport | current-base-compose-binding.result-4 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/static-23.json |
| base-compose-binding | base.pg-data-directory-volume | current-base-compose-binding.result-3 | foundation | exact | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/database-24.json |
| base-compose-binding | base.pg-database-identity | current-base-compose-binding.result-3 | foundation | exact | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/database-24.json |
| base-compose-binding | base.pg-user-identity | current-base-compose-binding.result-3 | foundation | exact | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/database-24.json |
| base-compose-binding | base.pg-password-authentication | current-base-compose-binding.result-3 | foundation | exact | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/database-24.json |
| base-healthy-secrecy | base.healthy-build-identity | current-base-healthy-secrecy.result-1 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/25.json |
| base-database-down | base.outage-alive | current-base-database-down.result-1 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/27.json |
| base-database-down | base.outage-status | current-base-database-down.result-2 | foundation | exact | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/27.json |
| base-database-down | base.outage-error | current-base-database-down.result-2 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/27.json |
| base-database-down | base.outage-message | current-base-database-down.result-2 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/27.json |
| base-database-down | base.outage-retryable | current-base-database-down.result-2 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/27.json |
| base-database-down | base.outage-secrecy | current-base-database-down.result-3 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/27.json |
| base-database-down | base.outage-build-identity | current-base-database-down.result-3 | foundation | invariant | PASS | - | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261010101259-98908-3113225605-candidate/requests/27.json |

### Evaluator controls

_无适用断言。_

### 失败与清理

| 项目 | 内容 |
|---|---|
| hard failure | 无 |
| first failure | 无 |
| failure reason | 无 |
| cleanup status | 0 |

### 当前阶段 reference gaps

_无。_

