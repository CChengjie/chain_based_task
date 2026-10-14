# C311 评测报告

> 主分数按 supported Contract 的 DAG 权重计算；原子断言分数只用于诊断。100/100 仅代表 supported 集合全部满足，必须同时查看 Evaluator Coverage 与 Requirement Coverage。

## 候选程序

| 项目 | 内容 |
|---|---|
| task | 01_FND-CUMULATIVE |
| profile | customer_bound |
| role | candidate |
| 状态 | DIAGNOSTIC_NOT_FULL_EVIDENCE |
| 开始时间（UTC） | 2026-10-12T05:43:31Z |
| 完成时间（UTC） | 2026-10-12T05:46:28Z |
| 运行时间 | 177 秒 |
| evidence | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261012054331-28758-1430210927-candidate |

### 分数

| 范围 | Contract 分数 | 断言通过 | 断言失败 | 适用断言 |
|---|---:|---:|---:|---:|
| 总体 | N/A | 3 | 4 | 7 |
| 继承范围 | N/A | 0 | 0 | 0 |
| 新增范围 | N/A | 0 | 4 | 4 |

**原子断言诊断分：N/A**（仅用于定位，不参与 Contract 加权总分）

### Contract 加权与 Evaluator Coverage

状态覆盖：active 27（权重 27），partial 22（权重 22），deferred 2（权重 2），blocked 0（权重 0）。

| 分组 | Contract 分数 | 已执行/适用 | 已执行权重/适用权重 | 通过 | 失败 | blocked |
|---|---:|---:|---:|---:|---:|---:|
| 全体 | N/A | 3/27 | 3/27 | 0 | 3 | 0 |
| inherited | N/A | 0/0 | 0/0 | 0 | 0 | 0 |
| current | N/A | 3/27 | 3/27 | 0 | 3 | 0 |


### 证据质量与限制

| evidence classes | evidence strength | limitations | unverified observable IDs |
|---|---|---|---|
| cross_state, runtime, secrecy, static | medium, strong | All four deployment binding observations are acquired, but invalid Compose/environment/volume binding calibration has not been run. Acquisition exists, but these observables lack complete certification evidence (including intended source-defect calibration)., Controlled credential/body/cookie/authorization sentinels and a real metrics leak mutant are checked; arbitrary constituent-supplied labels and all connection-string forms remain outside the current probe., Credential-in-path source mutant is caught; whole ordinary-log claim still lacks complete stack/absolute-path/body/query/cookie/auth branch coverage., Current build trace source hints do not prove compilation rather than prebuilt substitution; no outside-tree file-read observable acquisition exists., Current probe checks a fixed annex file path and byte equality, not all possible valid delivered catalogue layouts., Delivery root and runnable build are observed; source acquisition negative calibration is pending for this exact Contract. Acquisition exists, but these observables lack complete certification evidence (including intended source-defect calibration)., Discovered help rows, identifiers, edited content and metadata are preserved and repeated startup calibrated; arbitrary product records are not discovered or mutated., Discovered help rows, identifiers, edited content and metadata survive retained-volume recreation; arbitrary committed database contents are not discovered or mutated., Eight endpoints prove publication but not exactly-once persisted initial provisioning; lifecycle persistence proves an unambiguous discovered help set only., First-DDL delay and continuous health sampling verify the observed migration gate. This does not block the complete content provisioning phase or independently prove every migration and preset finishes before any healthy response., Invalid origin matrix and diagnostics are covered/calibrated. Valid https origin has not been exercised as a successful positive input., Multiple lifecycle logs and controlled sentinels are sampled; every listed stack/path/secret branch across all phases is not independently calibrated., Name, required labels and supplied service are fully acquired/calibrated. Increment sums all POST samples instead of binding the exact applicable {code,method,path,service} tuple., No automatic/documented noninteractive migration execution acquisition is mapped to this Contract., No schema-change/repeat-migration acquisition is mapped to this Contract., Only missing VI help content is exercised. Both observables also require missing-language status-label fallback and label_language, which are not exercised., Passive namespace capture now accepts both real application networks, observes normal API requests and PostgreSQL outage/recovery, and rejects an actual illegal outbound source mutant. Capture begins after initial startup, so the first startup connections remain unobserved; the complete normal-execution lifecycle is not certified., Raw caller/query sentinels are excluded, but hashing every unmatched path could pass while label cardinality remains unbounded., Recovery deadline is observed; never-recover/wrong-health source calibration pending. Acquisition exists, but these observables lack complete certification evidence (including intended source-defect calibration)., Schema-neutral help-row persistence is observed; arbitrary product tables/records are outside the discovery scope., Stopped PostgreSQL timing/body/process survival are observed and wrong-message mutant caught. Own result-1 acquisition does not separately test initial unavailable URL startup; result-3 full secrecy still needs exact credential/connection/build leak calibration., Successful relaunch with existing database is observed; intended non-idempotent/relaunch-failure source calibration pending. Acquisition exists, but these observables lack complete certification evidence (including intended source-defect calibration)., Unmatched GET response is fully checked and wrong NOT_FOUND mutant caught. Other API error families such as malformed JSON/405/422 do not all have media/type/secrecy checks., YAML shape, eight input list and controlled delivered Go tests are checked. The declared launch command is not executed; evidence strings are not semantically verified against delivered material., Exact diagnostic case subset; excluded assertions are NOT_EVALUATED; cannot certify full coverage or release. | current-base-api-errors.result-1, current-base-api-errors.result-3, current-base-compose-binding.result-1, current-base-compose-binding.result-2, current-base-compose-binding.result-3, current-base-compose-binding.result-4, current-base-database-down.result-1, current-base-database-down.result-3, current-base-database-up.result-1, current-base-delivered-image.result-1, current-base-delivered-image.result-2, current-base-existing-readiness.result-1, current-base-invalid-app_base_url.result-1, current-cov90-fnd-source-boundary-01.result-1, current-cov90-fnd-source-boundary-01.result-2, current-current-fnd-catalogue-fallback.result-1, current-current-fnd-catalogue-fallback.result-2, current-current-fnd-delivered-annex.result-1, current-current-fnd-startup-database-gate.result-1, current-current-fnd-startup-database-gate.result-2, current-current-fnd-startup-database-gate.result-3, current-ops-metrics-route-labels.result-1, current-ops-metrics-secrecy.result-1, current-ops-ordinary-log-secrecy-final.result-1, current-ops-ordinary-log-secrecy.result-1, current-ops-request-counter.result-2, current-prod-delivery-notes.result-2, current-prod-delivery-notes.result-4, current-prod-help-after-recreation.result-1, current-prod-help-after-restart.result-1, current-prod-initial-help-provisioning.result-1, untested-01_fnd-cumulative-10.3.result-1, untested-01_fnd-cumulative-11.1.result-1, untested-01_fnd-cumulative-11.2.result-1, untested-01_fnd-cumulative-11.3.result-1 |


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
| CURRENT-CURRENT-FND-DEFAULT-BUILD-DECLARATION | 1 | {"ref":"PASS","B":"PASS"} | - | FAIL | FAIL | 0 | - | current-current-fnd-default-build-declaration.result-1:FAIL |
| CURRENT-CURRENT-FND-DELIVERED-ANNEX | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-current-fnd-delivered-annex.result-1:NOT_EVALUATED |
| CURRENT-BASE-DELIVERED-IMAGE | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-delivered-image.result-1:NOT_EVALUATED, current-base-delivered-image.result-2:NOT_EVALUATED |
| CURRENT-BASE-COMPOSE-BINDING | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-compose-binding.result-1:NOT_EVALUATED, current-base-compose-binding.result-2:NOT_EVALUATED, current-base-compose-binding.result-3:NOT_EVALUATED, current-base-compose-binding.result-4:NOT_EVALUATED |
| CURRENT-BASE-INITIAL-HEALTH | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-initial-health.result-1:NOT_EVALUATED, current-base-initial-health.result-2:NOT_EVALUATED |
| CURRENT-BASE-HEALTHY-SECRECY | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-healthy-secrecy.result-1:NOT_EVALUATED |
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
| CURRENT-BASE-DATABASE-DOWN | 1 | {"ref":"PASS","B":"PASS"} | - | NOT_EVALUATED | NOT_EVALUATED | N/A | - | current-base-database-down.result-1:NOT_EVALUATED, current-base-database-down.result-2:NOT_EVALUATED, current-base-database-down.result-3:NOT_EVALUATED |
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
| CURRENT-BASE-VERSION-A | 1 | {"ref":"PASS","B":"PASS"} | - | FAIL | FAIL | 0 | - | current-base-version-a.result-1:FAIL |
| CURRENT-BASE-VERSION-B | 1 | {"ref":"PASS","B":"PASS"} | - | FAIL | FAIL | 0 | - | current-base-version-b.result-1:FAIL |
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
| current-fnd-default-build-declaration | current.fnd.default-build-runtime | current-current-fnd-default-build-declaration.result-1 | foundation | invariant | FAIL | JSON predicate failed | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261012054331-28758-1430210927-candidate/requests/fnd-default-build-1.json |
| base-version-a | base.version-identity-A | current-base-version-a.result-1 | foundation | invariant | FAIL | text assertion failed | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261012054331-28758-1430210927-candidate/requests/entrypoint-2.txt |
| base-version-a | base.version-newline-A | current-base-version-a.result-1 | foundation | invariant | FAIL | text assertion failed | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261012054331-28758-1430210927-candidate/requests/entrypoint-2.txt |
| base-version-b | base.embedded-B | current-base-version-b.result-1 | foundation | invariant | FAIL | text assertion failed | /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261012054331-28758-1430210927-candidate/requests/entrypoint-3.txt |

### Evaluator controls

_无适用断言。_

### 失败与清理

| 项目 | 内容 |
|---|---|
| hard failure | 无 |
| first failure | current-fnd-default-build-declaration.entrypoint |
| failure reason | version command did not exit within 15 seconds |
| cleanup status | 0 |

### 当前阶段 reference gaps

_无。_

