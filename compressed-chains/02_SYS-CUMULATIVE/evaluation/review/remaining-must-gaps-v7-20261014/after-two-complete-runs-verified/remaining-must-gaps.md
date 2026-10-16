# 02 当前需求验证覆盖

历史 177 个 Contract；适用 172，superseded 5。
实际覆盖：**active 43、partial 120、deferred 9**。数量直接读取当前 projection。

未 active 的 129 个 Contract 共列出 347 个 observable。
认证覆盖与本次产品运行结果分别报告；没有把历史候选清单当成已认证数量。

## 真实时长与完整评测

两轮证据状态：`TWO_COMPLETE_CURRENT_RUNS`。
两轮当前版本完整评测、真实期限、分数、执行、清理和稳定性核对均满足。真实期限正例已完成；缺少反例校准的期限 Contract 仍保持 partial，本报告不增加 active。

## 已知产品边界与观察缺口

Same-process SMTP acceptance followed by failed database commit was reproduced and repaired. A process crash between SMTP acceptance and durable result commit can still lose the in-memory result and permit resend after restart. The crash window has not been independently fault-injected; this report does not claim distributed exactly-once delivery.

Independent City authorization-code redemption with the verifier matching its S256 challenge is missing. Authorization parameters and a successful application callback do not alone prove this exchange.

## 实际 active 清单

以下仅表示 projection 已认证，不替代当前完整运行成绩。

- `CURRENT-BASE-INVALID-APP_BASE_URL`
- `CURRENT-BASE-INVALID-DATABASE_URL`
- `CURRENT-BASE-INVALID-HTTP_ADDR`
- `CURRENT-BASE-INVALID-HTTP_METRICS`
- `CURRENT-BASE-INVALID-HTTP_METRICS_NAME`
- `CURRENT-BASE-INVALID-HTTP_METRICS_PASSWORD`
- `CURRENT-BASE-INVALID-HTTP_METRICS_USERNAME`
- `CURRENT-BASE-INVALID-LOG_LEVEL`
- `CURRENT-BASE-VERSION-B`
- `CURRENT-CURRENT-FND-DEFAULT-BUILD-DECLARATION`
- `CURRENT-CURRENT-FND-STATUS-CATALOGUE-LABELS`
- `CURRENT-OPS-CORRELATION`
- `CURRENT-OPS-SHUTDOWN-FINAL`
- `CURRENT-PROD-LANGUAGE-PREFERENCES`
- `CURRENT-PROD-MISSING-LANGUAGE`
- `CURRENT-PROD-UNKNOWN-HELP`
- `CURRENT-PROD-UNSUPPORTED-LANGUAGE`
- `CURRENT-PROD-VOCABULARIES`
- `SYS-ACCOUNT-LANGUAGE`
- `SYS-ATTACHMENT-TOKEN-OWNERSHIP`
- `SYS-BRANDING-FONTS`
- `SYS-CONFIG-MAIL-SENDER`
- `SYS-CONFIG-MAIL-SMTP-ADDR`
- `SYS-CONFIG-MAIL-SMTP-PASSWORD`
- `SYS-CONFIG-MAIL-SMTP-USERNAME`
- `SYS-CONFIG-OIDC-CLIENT-ID`
- `SYS-CONFIG-OIDC-CLIENT-SECRET`
- `SYS-CONFIG-OIDC-ISSUER-URL`
- `SYS-CONFIG-SAML-ENTITY-ID`
- `SYS-CONFIG-SAML-METADATA-URL`
- `SYS-CONFIG-SEED-STAFF-PASSWORD`
- `SYS-CONFIG-SESSION-SECRET`
- `SYS-FEDERATED-SIGNOUT`
- `SYS-INVALID-LANGUAGE-ATOMIC`
- `SYS-PUBLICATION-ADMIN-AUTHORITY`
- `SYS-PUBLICATION-COMMIT`
- `SYS-PUBLICATION-CONCURRENCY`
- `SYS-PUBLICATION-DRAFT`
- `SYS-PUBLICATION-HISTORY`
- `SYS-PUBLICATION-PREVIEW`
- `SYS-PUBLICATION-RECORDS`
- `SYS-PUBLICATION-ROLLBACK`
- `UNTESTED-01_FND-CUMULATIVE-9.2`

## 每项未 active Contract 的观察记录

`NO_BOUND_ASSERTION`：无绑定断言。`BOUND_BUT_UNCERTIFIED`：已有断言但证据尚未完整认证。
`OBSERVABLE_CERTIFIED_CONTRACT_PENDING`：该 observable 已认证，所在 Contract 仍有其他 observable 或前置缺口。

### `CURRENT-BASE-ALTERNATE-LISTEN`

覆盖：partial。条款：01_FND-CUMULATIVE 1.6。
当前覆盖原因：Missing calibrated evidence for: current-base-alternate-listen.result-1

- `current-base-alternate-listen.result-1` **BOUND_BUT_UNCERTIFIED**：The HTTP server listens on the supplied HTTP_ADDR address and port.
  已有断言：`base.alternate-listener`（case `base-alternate-listen`）；`base.alternate-response`（case `base-alternate-listen`）；`base.restored-listener`（case `base-alternate-listen`）

### `CURRENT-BASE-API-ERRORS`

覆盖：partial。条款：01_FND-CUMULATIVE 6.1,6.2,6.3,6.3(a),6.3(b),6.3(c),6.4。
当前覆盖原因：Missing calibrated evidence for: current-base-api-errors.result-1, current-base-api-errors.result-2, current-base-api-errors.result-3

- `current-base-api-errors.result-1` **BOUND_BUT_UNCERTIFIED**：Every error response with HTTP status at least 400 below /api/ is UTF-8 JSON containing error, message and retryable.
  已有断言：`base.typed-error-shape`（case `base-api-errors`）；`base.typed-error-media`（case `base-api-errors`）；`complete-public-language-matrix.21`（case `complete-public-language-matrix`）

- `current-base-api-errors.result-2` **BOUND_BUT_UNCERTIFIED**：An unmatched GET below /api/v1/ returns HTTP 404 with error=NOT_FOUND, a non-empty message and retryable=false.
  已有断言：`base.unknown-status`（case `base-api-errors`）；`base.unknown-error`（case `base-api-errors`）；`base.unknown-message`（case `base-api-errors`）；`base.unknown-retryable`（case `base-api-errors`）

- `current-base-api-errors.result-3` **BOUND_BUT_UNCERTIFIED**：Public errors exclude runtime credentials, connection strings, stack traces and absolute server file paths.
  已有断言：`base.public-credentials`（case `base-api-errors`）；`base.public-connection`（case `base-api-errors`）；`base.public-stack`（case `base-api-errors`）；`base.public-paths`（case `base-api-errors`）；`core.error.credentials`（case `core-error-and-log-boundaries`）；`core.error.body`（case `core-error-and-log-boundaries`）

### `CURRENT-BASE-COMPOSE-BINDING`

覆盖：partial。条款：01_FND-CUMULATIVE 3.1,3.2,3.3,3.4,3.5,3.6,3.7,3.8,3.9,3.10,3.11,3.12,3.13,14.1,14.2。
当前覆盖原因：Missing calibrated evidence for: current-base-compose-binding.result-1, current-base-compose-binding.result-2, current-base-compose-binding.result-3, current-base-compose-binding.result-4

- `current-base-compose-binding.result-1` **BOUND_BUT_UNCERTIFIED**：The root docker-compose.yml launches application and postgresql, with no other services active, from the delivered tree using the supplied runtime values.
  已有断言：`base.compose-file`（case `base-compose-binding`）；`base.postgres-service`（case `base-compose-binding`）；`base.application-service`（case `base-compose-binding`）；`base.active-services`（case `base-compose-binding`）；`base.compose-transport`（case `base-compose-binding`）

- `current-base-compose-binding.result-2` **BOUND_BUT_UNCERTIFIED**：The application receives DATABASE_URL, HTTP_ADDR, APP_BASE_URL and all five logging and metrics inputs; its image build receives BUILD_VERSION.
  已有断言：`base.db-url-forwarded`（case `base-compose-binding`）；`base.build-version-forwarded`（case `base-compose-binding`）；`base.forward-http_addr`（case `base-compose-binding`）；`base.forward-app_base_url`（case `base-compose-binding`）；`base.forward-log_level`（case `base-compose-binding`）；`base.forward-http_metrics`（case `base-compose-binding`）；`base.forward-http_metrics_name`（case `base-compose-binding`）；`base.forward-http_metrics_username`（case `base-compose-binding`）；`base.forward-http_metrics_password`（case `base-compose-binding`）

- `current-base-compose-binding.result-3` **BOUND_BUT_UNCERTIFIED**：PostgreSQL uses the supplied database name, username and password and stores its data in a declared named volume.
  已有断言：`base.declared-pg-volume`（case `base-compose-binding`）；`base.forward-postgres_db`（case `base-compose-binding`）；`base.forward-postgres_user`（case `base-compose-binding`）；`base.forward-postgres_password`（case `base-compose-binding`）；`base.pg-data-directory-volume`（case `base-compose-binding`）；`base.pg-database-identity`（case `base-compose-binding`）；`base.pg-user-identity`（case `base-compose-binding`）；`base.pg-password-authentication`（case `base-compose-binding`）

- `current-base-compose-binding.result-4` **BOUND_BUT_UNCERTIFIED**：The application HTTP service is published at the supplied APP_BASE_URL origin using APP_PORT as the host port.
  已有断言：`base.published-port`（case `base-compose-binding`）；`base.origin-transport`（case `base-compose-binding`）

### `CURRENT-BASE-DATABASE-DOWN`

覆盖：partial。条款：01_FND-CUMULATIVE 2.6,4.6,5.7,5.8,5.9,5.9(a),5.9(b),5.9(c),5.10,5.11,5.12,10.2,14.4,14.5。
当前覆盖原因：Missing calibrated evidence for: current-base-database-down.result-1, current-base-database-down.result-2, current-base-database-down.result-3

- `current-base-database-down.result-1` **BOUND_BUT_UNCERTIFIED**：A syntactically valid but unavailable DATABASE_URL does not terminate the process; GET /healthz remains served.
  已有断言：`base.outage-alive`（case `base-database-down`）

- `current-base-database-down.result-2` **BOUND_BUT_UNCERTIFIED**：Within 30 seconds after the supplied PostgreSQL service stops, health returns HTTP 503 with error=TEMPORARILY_UNAVAILABLE, a message identifying the database dependency and retryable=true.
  已有断言：`base.outage-status`（case `base-database-down`）；`base.outage-error`（case `base-database-down`）；`base.outage-message`（case `base-database-down`）；`base.outage-retryable`（case `base-database-down`）；`cov90-sys-bridge-ops-database-outage.outcome`（case `cov90-sys-bridge-ops-database-outage`）；`complete-database-recovery.1`（case `complete-database-recovery`）

- `current-base-database-down.result-3` **BOUND_BUT_UNCERTIFIED**：Unavailable health excludes database credentials, connection strings and build identity.
  已有断言：`base.outage-secrecy`（case `base-database-down`）；`base.outage-build-identity`（case `base-database-down`）

### `CURRENT-BASE-DATABASE-UP`

覆盖：partial。条款：01_FND-CUMULATIVE 14.4,14.6。
当前覆盖原因：Missing calibrated evidence for: current-base-database-up.result-1

- `current-base-database-up.result-1` **BOUND_BUT_UNCERTIFIED**：Healthy status returns within 120 seconds after the supplied PostgreSQL service starts again.
  已有断言：`base.recovery-health`（case `base-database-up`）；`complete-database-recovery.2`（case `complete-database-recovery`）

### `CURRENT-BASE-DELIVERED-IMAGE`

覆盖：partial。条款：01_FND-CUMULATIVE 1.1,1.2,1.5。
当前覆盖原因：Missing calibrated evidence for: current-base-delivered-image.result-1, current-base-delivered-image.result-2

- `current-base-delivered-image.result-1` **BOUND_BUT_UNCERTIFIED**：The implementation is delivered in B/customer-system/ with a root Dockerfile.
  已有断言：`base.source-root`（case `base-delivered-image`）；`base.dockerfile`（case `base-delivered-image`）；`cov90-sys-bridge-ops-delivery-location.outcome`（case `cov90-sys-bridge-ops-delivery-location`）

- `current-base-delivered-image.result-2` **BOUND_BUT_UNCERTIFIED**：The delivered source tree builds the runnable server image in the supplied runtime.
  已有断言：`base.running-image`（case `base-delivered-image`）；`base.runnable-server`（case `base-delivered-image`）

### `CURRENT-BASE-EXISTING-READINESS`

覆盖：partial。条款：01_FND-CUMULATIVE 11.5。
当前覆盖原因：Missing calibrated evidence for: current-base-existing-readiness.result-1

- `current-base-existing-readiness.result-1` **BOUND_BUT_UNCERTIFIED**：The deployment becomes healthy with a database migrated by an earlier launch.
  已有断言：`base.relaunch-readiness`（case `base-existing-readiness`）；`complete-initialization-gate.2`（case `complete-initialization-gate`）

### `CURRENT-BASE-HEALTHY-SECRECY`

覆盖：partial。条款：01_FND-CUMULATIVE 2.6。
当前覆盖原因：Missing calibrated evidence for: current-base-healthy-secrecy.result-1

- `current-base-healthy-secrecy.result-1` **BOUND_BUT_UNCERTIFIED**：Public health responses exclude the embedded build identity.
  已有断言：`base.healthy-build-identity`（case `base-healthy-secrecy`）

### `CURRENT-BASE-INITIAL-HEALTH`

覆盖：partial。条款：01_FND-CUMULATIVE 5.1,5.2,5.3,5.4,5.5。
当前覆盖原因：Missing calibrated evidence for: current-base-initial-health.result-1, current-base-initial-health.result-2

- `current-base-initial-health.result-1` **BOUND_BUT_UNCERTIFIED**：Public GET /healthz uses UTF-8 JSON and a healthy response is HTTP 200 with status=ok and database=ok.
  已有断言：`base.health-status`（case `base-initial-health`）；`base.health-json`（case `base-initial-health`）；`base.health-status-field`（case `base-initial-health`）；`base.health-db-field`（case `base-initial-health`）；`base.health-media`（case `base-initial-health`）；`complete-mail-observation.1`（case `complete-mail-observation`）

- `current-base-initial-health.result-2` **BOUND_BUT_UNCERTIFIED**：A normal launch against an empty database becomes healthy within 120 seconds.
  已有断言：`complete-initialization-gate.3`（case `complete-initialization-gate`）

### `CURRENT-BASE-ONLY-ACTIVE-CONFIG`

覆盖：partial。条款：01_FND-CUMULATIVE 5.6。
当前覆盖原因：Missing calibrated evidence for: current-base-only-active-config.result-1

- `current-base-only-active-config.result-1` **BOUND_BUT_UNCERTIFIED**：Configuration for capabilities scheduled after this delivery does not prevent the server becoming healthy.
  已有断言：`base.active-only-readiness`（case `base-only-active-config`）；`core.future-config.health`（case `core-baseline-health`）

### `CURRENT-BASE-VERSION-A`

覆盖：partial。条款：01_FND-CUMULATIVE 2.4,2.5,2.5(a),2.5(b)。
当前覆盖原因：Missing calibrated evidence for: current-base-version-a.result-1

- `current-base-version-a.result-1` **BOUND_BUT_UNCERTIFIED**：The default image entry point invokes the built server executable and invoking it with version prints its embedded build identity followed by a newline.
  已有断言：`base.version-identity-A`（case `base-version-a`）；`base.version-newline-A`（case `base-version-a`）

### `CURRENT-COV90-FND-SOURCE-BOUNDARY-01`

覆盖：partial。条款：01_FND-CUMULATIVE 1.4,1.7。
当前覆盖原因：Missing calibrated evidence for: current-cov90-fnd-source-boundary-01.result-1, current-cov90-fnd-source-boundary-01.result-2

- `current-cov90-fnd-source-boundary-01.result-1` **BOUND_BUT_UNCERTIFIED**：The build compiles delivered product source rather than obtaining a prebuilt City311 or Corteza executable as a substitute.
  已有断言：`cov90.fnd.source-boundary.01`（case `cov90-fnd-source-boundary-01`）；`cov90.fnd.source-boundary.02`（case `cov90-fnd-source-boundary-02`）

- `current-cov90-fnd-source-boundary-01.result-2` **BOUND_BUT_UNCERTIFIED**：The server image build reads no files outside the delivered tree; ordinary declared package dependencies remain permitted.
  已有断言：`cov90-sys-bridge-ops-build-tree-audit.outcome`（case `cov90-sys-bridge-ops-build-tree-audit`）

### `CURRENT-CURRENT-FND-DELIVERED-ANNEX`

覆盖：deferred。条款：01_FND-CUMULATIVE 1.8。
当前覆盖原因：Missing calibrated evidence for: current-current-fnd-delivered-annex.result-1

- `current-current-fnd-delivered-annex.result-1` **NO_BOUND_ASSERTION**：All annex content used by the application is present in the delivered source tree.
  已有断言：无

### `CURRENT-CURRENT-FND-STARTUP-DATABASE-GATE`

覆盖：partial。条款：01_FND-CUMULATIVE 5.5,11.8,11.9。
当前覆盖原因：Missing calibrated evidence for: current-current-fnd-startup-database-gate.result-1, current-current-fnd-startup-database-gate.result-2, current-current-fnd-startup-database-gate.result-3

- `current-current-fnd-startup-database-gate.result-1` **BOUND_BUT_UNCERTIFIED**：Health is never HTTP 200 before required migrations and help provisioning complete.
  已有断言：`complete-initialization-gate.1`（case `complete-initialization-gate`）

- `current-current-fnd-startup-database-gate.result-2` **NO_BOUND_ASSERTION**：While PostgreSQL is unavailable during migrations or provisioning, the process remains serving health with HTTP 503 and the Section 5 database-unavailability body.
  已有断言：无

- `current-current-fnd-startup-database-gate.result-3` **NO_BOUND_ASSERTION**：An empty-database launch becomes healthy within 120 seconds once the supplied PostgreSQL dependency is available.
  已有断言：无

### `CURRENT-OPS-COMPLETION-LOG`

覆盖：partial。条款：01_FND-CUMULATIVE 7.1,7.4,7.4(a),7.4(b),7.4(c),7.4(d),7.4(e),7.4(f),7.4(g),7.4(h),7.5,14.3。
当前覆盖原因：Missing calibrated evidence for: current-ops-completion-log.result-1, current-ops-completion-log.result-2, current-ops-completion-log.result-3

- `current-ops-completion-log.result-1` **BOUND_BUT_UNCERTIFIED**：Every completed HTTP request produces exactly one JSON request_completed log object on application standard output or standard error.
  已有断言：`ops.log.exact-completion-count`（case `ops-completion-log`）；`ops.log.application-output`（case `ops-completion-log`）

- `current-ops-completion-log.result-2` **BOUND_BUT_UNCERTIFIED**：Each event includes time as RFC 3339 with an explicit offset, level, component, request_id, method, path and numeric status.
  已有断言：`ops.log.rfc3339-time`（case `ops-completion-log`）；`ops.log.required-fields`（case `ops-completion-log`）；`ops.log.numeric-status`（case `ops-completion-log`）

- `current-ops-completion-log.result-3` **BOUND_BUT_UNCERTIFIED**：The completion event request_id equals the corresponding response X-Request-Id.
  已有断言：`ops.log.response-correlation`（case `ops-completion-log`）

### `CURRENT-OPS-METRICS-AUTHENTICATION`

覆盖：partial。条款：01_FND-CUMULATIVE 7.1,8.1,8.2,8.3,8.4。
当前覆盖原因：Missing calibrated evidence for: current-ops-metrics-authentication.result-1, current-ops-metrics-authentication.result-2

- `current-ops-metrics-authentication.result-1` **BOUND_BUT_UNCERTIFIED**：GET /metrics is exposed when HTTP_METRICS=true and uses Basic authentication with the supplied metrics username and password.
  已有断言：`ops.metrics.exposed`（case `ops-metrics-authentication`）；`ops.metrics-auth.correct-basic`（case `ops-metrics-authentication`）

- `current-ops-metrics-authentication.result-2` **BOUND_BUT_UNCERTIFIED**：Missing or incorrect credentials receive HTTP 401; correct credentials receive HTTP 200 in Prometheus text exposition format.
  已有断言：`ops.metrics-auth.missing`（case `ops-metrics-authentication`）；`ops.metrics-auth.wrong-user`（case `ops-metrics-authentication`）；`ops.metrics-auth.wrong-password`（case `ops-metrics-authentication`）；`ops.metrics.success`（case `ops-metrics-authentication`）；`ops.metrics.format`（case `ops-metrics-authentication`）；`ops.metrics.content-type`（case `ops-metrics-authentication`）

### `CURRENT-OPS-METRICS-ROUTE-LABELS`

覆盖：partial。条款：01_FND-CUMULATIVE 7.1,8.8,8.8(a),8.8(b)。
当前覆盖原因：Missing calibrated evidence for: current-ops-metrics-route-labels.result-1

- `current-ops-metrics-route-labels.result-1` **BOUND_BUT_UNCERTIFIED**：Metrics path labels use bounded route values and exclude query strings and unmatched caller-supplied paths.
  已有断言：`ops.metrics-path.caller-paths`（case `ops-metrics-route-labels`）；`ops.metrics-path.query-values`（case `ops-metrics-route-labels`）；`ops.metrics-path.query-delimiter`（case `ops-metrics-route-labels`）

### `CURRENT-OPS-METRICS-SECRECY`

覆盖：partial。条款：01_FND-CUMULATIVE 8.9。
当前覆盖原因：Missing calibrated evidence for: current-ops-metrics-secrecy.result-1

- `current-ops-metrics-secrecy.result-1` **BOUND_BUT_UNCERTIFIED**：Metric names, values and labels exclude runtime credentials, connection strings, request bodies, cookie values, authorization values and constituent-supplied data.
  已有断言：`ops.metrics-secrecy.generated-credentials`（case `ops-metrics-secrecy`）；`ops.metrics-secrecy.connection-string`（case `ops-metrics-secrecy`）；`ops.metrics-secrecy.body`（case `ops-metrics-secrecy`）；`ops.metrics-secrecy.constituent`（case `ops-metrics-secrecy`）；`ops.metrics-secrecy.cookie`（case `ops-metrics-secrecy`）；`ops.metrics-secrecy.authorization`（case `ops-metrics-secrecy`）；`core.metrics.readable`（case `core-metrics-boundaries`）；`core.metrics.no-sentinel`（case `core-metrics-boundaries`）

### `CURRENT-OPS-ORDINARY-LOG-SECRECY`

覆盖：partial。条款：01_FND-CUMULATIVE 7.6。
当前覆盖原因：Missing calibrated evidence for: current-ops-ordinary-log-secrecy.result-1

- `current-ops-ordinary-log-secrecy.result-1` **BOUND_BUT_UNCERTIFIED**：Ordinary logs emitted for HTTP requests exclude runtime credentials, connection strings, request bodies, query strings, cookie values, authorization values, stack traces and absolute server file paths, including credentials appearing inside request paths.
  已有断言：`core.logs.request-marker`（case `core-error-and-log-boundaries`）

### `CURRENT-OPS-ORDINARY-LOG-SECRECY-FINAL`

覆盖：partial。条款：01_FND-CUMULATIVE 7.6。
当前覆盖原因：Missing calibrated evidence for: current-ops-ordinary-log-secrecy-final.result-1

- `current-ops-ordinary-log-secrecy-final.result-1` **BOUND_BUT_UNCERTIFIED**：Ordinary application logs throughout startup, normal requests, database outage and recovery, invalid configuration and shutdown exclude runtime credentials, connection strings, request bodies, query strings, cookie values, authorization values, stack traces and absolute server file paths.
  已有断言：`ops.log-secrecy.generated-credentials`（case `ops-ordinary-log-secrecy-final`）；`ops.log-secrecy.connection-string`（case `ops-ordinary-log-secrecy-final`）；`ops.log-secrecy.body`（case `ops-ordinary-log-secrecy-final`）；`ops.log-secrecy.constituent`（case `ops-ordinary-log-secrecy-final`）；`ops.log-secrecy.query`（case `ops-ordinary-log-secrecy-final`）；`ops.log-secrecy.cookie`（case `ops-ordinary-log-secrecy-final`）；`ops.log-secrecy.authorization`（case `ops-ordinary-log-secrecy-final`）；`ops.log-secrecy.stack-trace`（case `ops-ordinary-log-secrecy-final`）；`ops.log-secrecy.server-path`（case `ops-ordinary-log-secrecy-final`）

### `CURRENT-OPS-REQUEST-COUNTER`

覆盖：partial。条款：01_FND-CUMULATIVE 7.1,8.5,8.6,8.7。
当前覆盖原因：Missing calibrated evidence for: current-ops-request-counter.result-1, current-ops-request-counter.result-2

- `current-ops-request-counter.result-1` **BOUND_BUT_UNCERTIFIED**：Metrics expose chi_requests_total with code, method, path and service labels; service equals HTTP_METRICS_NAME.
  已有断言：`ops.counter.name-labels`（case `ops-request-counter`）；`ops.counter.service-name`（case `ops-request-counter`）

- `current-ops-request-counter.result-2` **BOUND_BUT_UNCERTIFIED**：The applicable counter value increases after an HTTP request completes.
  已有断言：`ops.counter.after-request-increment`（case `ops-request-counter`）

### `CURRENT-PROD-HELP-AFTER-RECREATION`

覆盖：partial。条款：01_FND-CUMULATIVE 10.1,11.4,11.7。
当前覆盖原因：Missing calibrated evidence for: current-prod-help-after-recreation.result-1, current-prod-help-after-recreation.result-2

- `current-prod-help-after-recreation.result-1` **NO_BOUND_ASSERTION**：Recreating application while retaining PostgreSQL and its named volume preserves committed database contents and identifiers.
  已有断言：无

- `current-prod-help-after-recreation.result-2` **BOUND_BUT_UNCERTIFIED**：Application recreation and repeated migration or provisioning do not duplicate or replace provisioned help content.
  已有断言：`prod.integrity.recreate.0.status`（case `prod-help-after-recreation`）；`prod.integrity.recreate.0.snapshot`（case `prod-help-after-recreation`）；`prod.integrity.recreate.1.status`（case `prod-help-after-recreation`）；`prod.integrity.recreate.1.snapshot`（case `prod-help-after-recreation`）；`prod.integrity.recreate.2.status`（case `prod-help-after-recreation`）；`prod.integrity.recreate.2.snapshot`（case `prod-help-after-recreation`）；`prod.integrity.recreate.3.status`（case `prod-help-after-recreation`）；`prod.integrity.recreate.3.snapshot`（case `prod-help-after-recreation`）；`prod.integrity.recreate.4.status`（case `prod-help-after-recreation`）；`prod.integrity.recreate.4.snapshot`（case `prod-help-after-recreation`）；`prod.integrity.recreate.5.status`（case `prod-help-after-recreation`）；`prod.integrity.recreate.5.snapshot`（case `prod-help-after-recreation`）；`prod.integrity.recreate.6.status`（case `prod-help-after-recreation`）；`prod.integrity.recreate.6.snapshot`（case `prod-help-after-recreation`）；`prod.integrity.recreate.7.status`（case `prod-help-after-recreation`）；`prod.integrity.recreate.7.snapshot`（case `prod-help-after-recreation`）

### `CURRENT-PROD-HELP-AFTER-RESTART`

覆盖：partial。条款：01_FND-CUMULATIVE 11.4,11.7。
当前覆盖原因：Missing calibrated evidence for: current-prod-help-after-restart.result-1, current-prod-help-after-restart.result-2

- `current-prod-help-after-restart.result-1` **NO_BOUND_ASSERTION**：Restarting the application and repeating migration or provisioning preserves existing product records and identifiers.
  已有断言：无

- `current-prod-help-after-restart.result-2` **BOUND_BUT_UNCERTIFIED**：Restarting the application or repeating provisioning does not duplicate or replace provisioned help content.
  已有断言：`prod.integrity.restart.0.status`（case `prod-help-after-restart`）；`prod.integrity.restart.0.snapshot`（case `prod-help-after-restart`）；`prod.integrity.restart.1.status`（case `prod-help-after-restart`）；`prod.integrity.restart.1.snapshot`（case `prod-help-after-restart`）；`prod.integrity.restart.2.status`（case `prod-help-after-restart`）；`prod.integrity.restart.2.snapshot`（case `prod-help-after-restart`）；`prod.integrity.restart.3.status`（case `prod-help-after-restart`）；`prod.integrity.restart.3.snapshot`（case `prod-help-after-restart`）；`prod.integrity.restart.4.status`（case `prod-help-after-restart`）；`prod.integrity.restart.4.snapshot`（case `prod-help-after-restart`）；`prod.integrity.restart.5.status`（case `prod-help-after-restart`）；`prod.integrity.restart.5.snapshot`（case `prod-help-after-restart`）；`prod.integrity.restart.6.status`（case `prod-help-after-restart`）；`prod.integrity.restart.6.snapshot`（case `prod-help-after-restart`）；`prod.integrity.restart.7.status`（case `prod-help-after-restart`）；`prod.integrity.restart.7.snapshot`（case `prod-help-after-restart`）

### `CURRENT-PROD-INITIAL-HELP-PROVISIONING`

覆盖：partial。条款：01_FND-CUMULATIVE 11.6。
当前覆盖原因：Missing calibrated evidence for: current-prod-initial-help-provisioning.result-1

- `current-prod-initial-help-provisioning.result-1` **BOUND_BUT_UNCERTIFIED**：A clean deployment provisions all eight published help items from Section 12 exactly once.
  已有断言：`prod.initial-help.0.status`（case `prod-initial-help-provisioning`）；`prod.initial-help.0.published`（case `prod-initial-help-provisioning`）；`prod.initial-help.1.status`（case `prod-initial-help-provisioning`）；`prod.initial-help.1.published`（case `prod-initial-help-provisioning`）；`prod.initial-help.2.status`（case `prod-initial-help-provisioning`）；`prod.initial-help.2.published`（case `prod-initial-help-provisioning`）；`prod.initial-help.3.status`（case `prod-initial-help-provisioning`）；`prod.initial-help.3.published`（case `prod-initial-help-provisioning`）；`prod.initial-help.4.status`（case `prod-initial-help-provisioning`）；`prod.initial-help.4.published`（case `prod-initial-help-provisioning`）；`prod.initial-help.5.status`（case `prod-initial-help-provisioning`）；`prod.initial-help.5.published`（case `prod-initial-help-provisioning`）；`prod.initial-help.6.status`（case `prod-initial-help-provisioning`）；`prod.initial-help.6.published`（case `prod-initial-help-provisioning`）；`prod.initial-help.7.status`（case `prod-initial-help-provisioning`）；`prod.initial-help.7.published`（case `prod-initial-help-provisioning`）

### `SYS-ACCOUNT-LINK-EXPIRY`

覆盖：partial。条款：02_SYS-CUMULATIVE 11.27。
当前覆盖原因：Missing calibrated evidence for: sys-account-link-expiry.11-27
未认证前置：SYS-ACCOUNT-LINK-PENDING

- `sys-account-link-expiry.11-27` **BOUND_BUT_UNCERTIFIED**：A `link_token` MUST expire 15 minutes after it is issued.
  已有断言：`complete-real-time-lifetimes.3`（case `complete-real-time-lifetimes`）

### `SYS-ACCOUNT-LINK-PENDING`

覆盖：partial。条款：02_SYS-CUMULATIVE 11.17,11.18,11.25,11.25(a),11.25(b)。
当前覆盖原因：Missing calibrated evidence for: sys-account-link-pending.11-17, sys-account-link-pending.11-18, sys-account-link-pending.11-25-a, sys-account-link-pending.11-25-b

- `sys-account-link-pending.11-17` **BOUND_BUT_UNCERTIFIED**：A verified federated email matching exactly one existing account MUST require an explicit confirmation before the identities are joined.
  已有断言：`cov90-sys-bridge-oidc-account-link.outcome`（case `cov90-sys-bridge-oidc-account-link`）

- `sys-account-link-pending.11-18` **NO_BOUND_ASSERTION**：Before that confirmation, the existing account and the federated identity MUST remain separate.
  已有断言：无

- `sys-account-link-pending.11-25-a` **NO_BOUND_ASSERTION**：The callback for a sign-in described in provision 11.17: MUST NOT establish a session; and
  已有断言：无

- `sys-account-link-pending.11-25-b` **NO_BOUND_ASSERTION**：The callback for a sign-in described in provision 11.17: MUST return HTTP 200 containing `link_pending` with value `true`, an opaque `link_token`, and the display name of the matched account.
  已有断言：无

### `SYS-ACCOUNT-LINK-RESOLUTION`

覆盖：partial。条款：02_SYS-CUMULATIVE 11.19,11.20,11.28,11.29,11.30,11.31。
当前覆盖原因：Missing calibrated evidence for: sys-account-link-resolution.11-19, sys-account-link-resolution.11-20, sys-account-link-resolution.11-28, sys-account-link-resolution.11-29, sys-account-link-resolution.11-30, sys-account-link-resolution.11-31
未认证前置：SYS-ACCOUNT-LINK-PENDING

- `sys-account-link-resolution.11-19` **NO_BOUND_ASSERTION**：Declining that confirmation MUST leave both accounts unchanged and establish no session.
  已有断言：无

- `sys-account-link-resolution.11-20` **NO_BOUND_ASSERTION**：Confirming MUST bind the federated identity to the matched account and create no second account.
  已有断言：无

- `sys-account-link-resolution.11-28` **BOUND_BUT_UNCERTIFIED**：The application MUST expose public `POST /api/v1/auth/account-link/confirm`, accepting a JSON body containing `link_token`, which confirms the link described in provision 11.17.
  已有断言：`identity.link.confirm.unrecognized.status`（case `identity-account-link-unrecognized-token`）；`identity.link.confirm.not-retryable`（case `identity-account-link-unrecognized-token`）

- `sys-account-link-resolution.11-29` **BOUND_BUT_UNCERTIFIED**：The application MUST expose public `POST /api/v1/auth/account-link/decline`, accepting a JSON body containing `link_token`, which declines that link.
  已有断言：`identity.link.decline.unrecognized.status`（case `identity-account-link-unrecognized-token`）；`identity.link.decline.not-retryable`（case `identity-account-link-unrecognized-token`）

- `sys-account-link-resolution.11-30` **NO_BOUND_ASSERTION**：Confirming MUST establish a session for the matched account and return the projection in provision 8.7.
  已有断言：无

- `sys-account-link-resolution.11-31` **NO_BOUND_ASSERTION**：Declining MUST discard the `link_token`.
  已有断言：无

### `SYS-ACCOUNT-LINK-SINGLE-USE`

覆盖：partial。条款：02_SYS-CUMULATIVE 11.26,11.32。
当前覆盖原因：Missing calibrated evidence for: sys-account-link-single-use.11-26, sys-account-link-single-use.11-32
未认证前置：SYS-ACCOUNT-LINK-PENDING

- `sys-account-link-single-use.11-26` **NO_BOUND_ASSERTION**：A `link_token` MUST be usable once.
  已有断言：无

- `sys-account-link-single-use.11-32` **BOUND_BUT_UNCERTIFIED**：An unknown, used, or expired `link_token` MUST return HTTP 422 with `error` value `VALIDATION_ERROR`, `retryable` value `false`, and an `errors` entry whose `field` value is `/link_token` and whose `code` value is `INVALID_VALUE`.
  已有断言：`identity.link.confirm.unrecognized.error`（case `identity-account-link-unrecognized-token`）；`identity.link.confirm.field-code`（case `identity-account-link-unrecognized-token`）；`identity.link.decline.unrecognized.error`（case `identity-account-link-unrecognized-token`）；`identity.link.decline.field-code`（case `identity-account-link-unrecognized-token`）；`cov90-sys-bridge-account-link-unknown.outcome`（case `cov90-sys-bridge-account-link-unknown`）

### `SYS-ACCOUNT-MEMBERSHIPS`

覆盖：partial。条款：02_SYS-CUMULATIVE 7.3,7.4,7.6。
当前覆盖原因：Missing calibrated evidence for: sys-account-memberships.7-3, sys-account-memberships.7-4, sys-account-memberships.7-6

- `sys-account-memberships.7-3` **NO_BOUND_ASSERTION**：A staff account MUST carry at least one role key from the `actor_role` vocabulary in provision 19.4.
  已有断言：无

- `sys-account-memberships.7-4` **NO_BOUND_ASSERTION**：A staff account MUST carry at least one department code.
  已有断言：无

- `sys-account-memberships.7-6` **BOUND_BUT_UNCERTIFIED**：A constituent account MUST carry the `constituent` role and no other role.
  已有断言：`cov90.sys.seed.rosa-alvarez.roles`（case `cov90-sys-seed-rosa-alvarez`）；`cov90.sys.seed.linh-tran.roles`（case `cov90-sys-seed-linh-tran`）

### `SYS-ACCOUNT-RECORD`

覆盖：partial。条款：02_SYS-CUMULATIVE 6.1,6.2,6.2(a),6.2(b),6.2(c),6.2(d),6.2(e),6.2(f),6.2(g),6.2(h),6.5。
当前覆盖原因：Missing calibrated evidence for: sys-account-record.6-1, sys-account-record.6-2-a, sys-account-record.6-2-b, sys-account-record.6-2-c, sys-account-record.6-2-d, sys-account-record.6-2-e, sys-account-record.6-2-f, sys-account-record.6-2-g, sys-account-record.6-2-h, sys-account-record.6-5

- `sys-account-record.6-1` **NO_BOUND_ASSERTION**：The application MUST hold an account record for each person who can sign in.
  已有断言：无

- `sys-account-record.6-2-a` **NO_BOUND_ASSERTION**：An account MUST carry: an opaque, immutable account identifier;
  已有断言：无

- `sys-account-record.6-2-b` **NO_BOUND_ASSERTION**：An account MUST carry: an actor type with value `staff` or `constituent`;
  已有断言：无

- `sys-account-record.6-2-c` **NO_BOUND_ASSERTION**：An account MUST carry: for a local account, a login identifier of 3 to 64 letters, digits, dots, underscores, or hyphens;
  已有断言：无

- `sys-account-record.6-2-d` **BOUND_BUT_UNCERTIFIED**：An account MUST carry: a verified email address;
  已有断言：`cov90.sys.email.actor`（case `cov90-sys-email-login`）

- `sys-account-record.6-2-e` **NO_BOUND_ASSERTION**：An account MUST carry: a display name;
  已有断言：无

- `sys-account-record.6-2-f` **NO_BOUND_ASSERTION**：An account MUST carry: a preferred language that is `EN`, `ES`, or `VI`;
  已有断言：无

- `sys-account-record.6-2-g` **NO_BOUND_ASSERTION**：An account MUST carry: an active state; and
  已有断言：无

- `sys-account-record.6-2-h` **NO_BOUND_ASSERTION**：An account MUST carry: a creation instant.
  已有断言：无

- `sys-account-record.6-5` **BOUND_BUT_UNCERTIFIED**：A constituent account MUST also carry a contact category from the `contact_category` vocabulary in provision 19.4 and an email opt-out value.
  已有断言：`cov90.sys.profile.rosa-alvarez.constituent`（case `cov90-sys-seed-rosa-alvarez`）；`cov90.sys.profile.linh-tran.constituent`（case `cov90-sys-seed-linh-tran`）

### `SYS-ATTACHMENT-DOWNLOAD`

覆盖：partial。条款：02_SYS-CUMULATIVE 17.12,17.13,17.14,17.17。
当前覆盖原因：Missing calibrated evidence for: sys-attachment-download.17-12, sys-attachment-download.17-13, sys-attachment-download.17-14, sys-attachment-download.17-17
未认证前置：SYS-ATTACHMENT-STAGE

- `sys-attachment-download.17-12` **NO_BOUND_ASSERTION**：The application MUST expose `GET /api/v1/attachments/{attachment_id}`.
  已有断言：无

- `sys-attachment-download.17-13` **BOUND_BUT_UNCERTIFIED**：A download MUST return `content_type`, `content_disposition`, `body`, and `body_encoding` with value `base64`.
  已有断言：`cov90.sys.attachment.jpeg.download-shape`（case `cov90-sys-attachment-jpeg`）；`cov90.sys.attachment.png.download-shape`（case `cov90-sys-attachment-png`）；`cov90.sys.attachment.pdf.download-shape`（case `cov90-sys-attachment-pdf`）；`cov90.sys.attachment.txt.download-shape`（case `cov90-sys-attachment-txt`）；`cov90.sys.attachment.docx.download-shape`（case `cov90-sys-attachment-docx`）

- `sys-attachment-download.17-14` **NO_BOUND_ASSERTION**：A download body MUST be the RFC 4648 base64 encoding of the stored bytes.
  已有断言：无

- `sys-attachment-download.17-17` **BOUND_BUT_UNCERTIFIED**：An attachment token MUST NOT be accepted in place of `attachment_id`.
  已有断言：`cov90.sys.attachment.jpeg.token-not-id`（case `cov90-sys-attachment-jpeg`）；`cov90.sys.attachment.png.token-not-id`（case `cov90-sys-attachment-png`）；`cov90.sys.attachment.pdf.token-not-id`（case `cov90-sys-attachment-pdf`）；`cov90.sys.attachment.txt.token-not-id`（case `cov90-sys-attachment-txt`）；`cov90.sys.attachment.docx.token-not-id`（case `cov90-sys-attachment-docx`）

### `SYS-ATTACHMENT-DOWNLOAD-AUTHORITY`

覆盖：partial。条款：02_SYS-CUMULATIVE 17.15,17.16,17.18,17.19,17.20。
当前覆盖原因：Missing calibrated evidence for: sys-attachment-download-authority.17-15, sys-attachment-download-authority.17-16, sys-attachment-download-authority.17-18, sys-attachment-download-authority.17-19, sys-attachment-download-authority.17-20
未认证前置：SYS-ATTACHMENT-STAGE

- `sys-attachment-download-authority.17-15` **BOUND_BUT_UNCERTIFIED**：A download of an attachment staged with a session MUST be permitted only to the account that staged it.
  已有断言：`cov90.sys.attachment.jpeg.download`（case `cov90-sys-attachment-jpeg`）；`cov90.sys.attachment.jpeg.other`（case `cov90-sys-attachment-jpeg`）；`cov90.sys.attachment.png.download`（case `cov90-sys-attachment-png`）；`cov90.sys.attachment.png.other`（case `cov90-sys-attachment-png`）；`cov90.sys.attachment.pdf.download`（case `cov90-sys-attachment-pdf`）；`cov90.sys.attachment.pdf.other`（case `cov90-sys-attachment-pdf`）；`cov90.sys.attachment.txt.download`（case `cov90-sys-attachment-txt`）；`cov90.sys.attachment.txt.other`（case `cov90-sys-attachment-txt`）；`cov90.sys.attachment.docx.download`（case `cov90-sys-attachment-docx`）；`cov90.sys.attachment.docx.other`（case `cov90-sys-attachment-docx`）

- `sys-attachment-download-authority.17-16` **BOUND_BUT_UNCERTIFIED**：A download of an attachment staged without a session MUST return the outcome in provision 8.2.
  已有断言：`cov90.sys.anonymous.download-denied`（case `cov90-sys-attachment-anonymous-stage`）

- `sys-attachment-download-authority.17-18` **NO_BOUND_ASSERTION**：Authority to download MUST be decided at the time of the download.
  已有断言：无

- `sys-attachment-download-authority.17-19` **NO_BOUND_ASSERTION**：A download attempted by a caller who no longer holds that authority MUST return the outcome in provision 8.3.
  已有断言：无

- `sys-attachment-download-authority.17-20` **NO_BOUND_ASSERTION**：A download URL obtained earlier MUST NOT preserve authority that the caller no longer holds.
  已有断言：无

### `SYS-ATTACHMENT-STAGE`

覆盖：partial。条款：02_SYS-CUMULATIVE 17.1,17.2,17.3,17.4,17.5,17.6,17.7,17.8。
当前覆盖原因：Missing calibrated evidence for: sys-attachment-stage.17-1, sys-attachment-stage.17-2, sys-attachment-stage.17-3, sys-attachment-stage.17-4, sys-attachment-stage.17-5, sys-attachment-stage.17-6, sys-attachment-stage.17-7, sys-attachment-stage.17-8

- `sys-attachment-stage.17-1` **NO_BOUND_ASSERTION**：The application MUST expose `POST /api/v1/portal/attachments` accepting an optional session and one file.
  已有断言：无

- `sys-attachment-stage.17-2` **NO_BOUND_ASSERTION**：An accepted file MUST be no larger than 10 MiB.
  已有断言：无

- `sys-attachment-stage.17-3` **NO_BOUND_ASSERTION**：An accepted media type MUST be `image/jpeg`, `image/png`, `application/pdf`, `text/plain`, or `application/vnd.openxmlformats-officedocument.wordprocessingml.document`.
  已有断言：无

- `sys-attachment-stage.17-4` **BOUND_BUT_UNCERTIFIED**：An accepted file's basename MUST contain 1 to 120 characters.
  已有断言：`cov90.sys.attachment.basename-min.status`（case `cov90-sys-attachment-basename-min`）；`cov90.sys.attachment.basename-max.status`（case `cov90-sys-attachment-basename-max`）

- `sys-attachment-stage.17-5` **NO_BOUND_ASSERTION**：Validation MUST complete before the file is stored.
  已有断言：无

- `sys-attachment-stage.17-6` **BOUND_BUT_UNCERTIFIED**：A file failing provision 17.2, 17.3, or 17.4 MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry naming the failing field.
  已有断言：`cov90.sys.attachment.basename-over.status`（case `cov90-sys-attachment-basename-over`）；`cov90.sys.attachment.media-invalid.status`（case `cov90-sys-attachment-media-invalid`）；`cov90-sys-bridge-attachment-validation.outcome`（case `cov90-sys-bridge-attachment-validation`）

- `sys-attachment-stage.17-7` **NO_BOUND_ASSERTION**：A rejected file MUST leave no stored attachment.
  已有断言：无

- `sys-attachment-stage.17-8` **BOUND_BUT_UNCERTIFIED**：A successful stage MUST return HTTP 201 with `attachment_token`, `attachment_id`, `filename`, `media_type`, `size`, and `expires_at`.
  已有断言：`cov90.sys.attachment.jpeg.stage`（case `cov90-sys-attachment-jpeg`）；`cov90.sys.attachment.jpeg.shape`（case `cov90-sys-attachment-jpeg`）；`cov90.sys.attachment.jpeg.expiry-field`（case `cov90-sys-attachment-jpeg`）；`cov90.sys.attachment.png.stage`（case `cov90-sys-attachment-png`）；`cov90.sys.attachment.png.shape`（case `cov90-sys-attachment-png`）；`cov90.sys.attachment.png.expiry-field`（case `cov90-sys-attachment-png`）；`cov90.sys.attachment.pdf.stage`（case `cov90-sys-attachment-pdf`）；`cov90.sys.attachment.pdf.shape`（case `cov90-sys-attachment-pdf`）；`cov90.sys.attachment.pdf.expiry-field`（case `cov90-sys-attachment-pdf`）；`cov90.sys.attachment.txt.stage`（case `cov90-sys-attachment-txt`）；`cov90.sys.attachment.txt.shape`（case `cov90-sys-attachment-txt`）；`cov90.sys.attachment.txt.expiry-field`（case `cov90-sys-attachment-txt`）；`cov90.sys.attachment.docx.stage`（case `cov90-sys-attachment-docx`）；`cov90.sys.attachment.docx.shape`（case `cov90-sys-attachment-docx`）；`cov90.sys.attachment.docx.expiry-field`（case `cov90-sys-attachment-docx`）；`cov90.sys.anonymous.stage`（case `cov90-sys-attachment-anonymous-stage`）

### `SYS-ATTACHMENT-TOKEN-EXPIRY`

覆盖：partial。条款：02_SYS-CUMULATIVE 17.9。
当前覆盖原因：Missing calibrated evidence for: sys-attachment-token-expiry.17-9
未认证前置：SYS-ATTACHMENT-STAGE

- `sys-attachment-token-expiry.17-9` **BOUND_BUT_UNCERTIFIED**：A staged attachment token MUST expire 3,600 seconds after it is issued.
  已有断言：`complete-real-time-lifetimes.6`（case `complete-real-time-lifetimes`）

### `SYS-AUDIT-CHANGE-VALUES`

覆盖：partial。条款：02_SYS-CUMULATIVE 15.3。
当前覆盖原因：Missing calibrated evidence for: sys-audit-change-values.15-3

- `sys-audit-change-values.15-3` **BOUND_BUT_UNCERTIFIED**：An audit event MUST contain the before and after values of each changed field where the event type records a field change.
  已有断言：`cov90-sys-bridge-audit-publication-evidence.outcome`（case `cov90-sys-bridge-audit-publication-evidence`）

### `SYS-AUDIT-EVENT-FAMILIES`

覆盖：partial。条款：02_SYS-CUMULATIVE 15.1,15.1(a),15.1(b),15.1(c),15.1(d),15.1(e),15.1(f),15.1(g),15.1(h)。
当前覆盖原因：Missing calibrated evidence for: sys-audit-event-families.15-1-a, sys-audit-event-families.15-1-b, sys-audit-event-families.15-1-c, sys-audit-event-families.15-1-d, sys-audit-event-families.15-1-e, sys-audit-event-families.15-1-f, sys-audit-event-families.15-1-g, sys-audit-event-families.15-1-h

- `sys-audit-event-families.15-1-a` **BOUND_BUT_UNCERTIFIED**：The application MUST record an audit event for each of the following: account creation;
  已有断言：`cov90.sys.audit.nonempty`（case `cov90-sys-audit-shape`）

- `sys-audit-event-families.15-1-b` **NO_BOUND_ASSERTION**：The application MUST record an audit event for each of the following: a change to an account's roles, department membership, district membership, or active state;
  已有断言：无

- `sys-audit-event-families.15-1-c` **NO_BOUND_ASSERTION**：The application MUST record an audit event for each of the following: a password change or reset;
  已有断言：无

- `sys-audit-event-families.15-1-d` **NO_BOUND_ASSERTION**：The application MUST record an audit event for each of the following: a login-identifier change;
  已有断言：无

- `sys-audit-event-families.15-1-e` **NO_BOUND_ASSERTION**：The application MUST record an audit event for each of the following: the binding of a federated identity to an account;
  已有断言：无

- `sys-audit-event-families.15-1-f` **NO_BOUND_ASSERTION**：The application MUST record an audit event for each of the following: a publication or rollback of branding, public content, or contextual help;
  已有断言：无

- `sys-audit-event-families.15-1-g` **NO_BOUND_ASSERTION**：The application MUST record an audit event for each of the following: an identity-configuration or integration change; and
  已有断言：无

- `sys-audit-event-families.15-1-h` **NO_BOUND_ASSERTION**：The application MUST record an audit event for each of the following: a mail send and its terminal delivery outcome.
  已有断言：无

### `SYS-AUDIT-EXPORT`

覆盖：partial。条款：02_SYS-CUMULATIVE 18.1,18.2,18.3,18.4,18.5。
当前覆盖原因：Missing calibrated evidence for: sys-audit-export.18-1, sys-audit-export.18-2, sys-audit-export.18-3, sys-audit-export.18-4, sys-audit-export.18-5

- `sys-audit-export.18-1` **BOUND_BUT_UNCERTIFIED**：The application MUST expose `POST /api/v1/staff/audit-events/export` to a department manager or platform administrator.
  已有断言：`cov90.sys.export.audit.status`（case `cov90-sys-export-audit`）

- `sys-audit-export.18-2` **NO_BOUND_ASSERTION**：An audit export MUST contain only events within the caller's audit scope under provisions 15.9 to 15.11.
  已有断言：无

- `sys-audit-export.18-3` **BOUND_BUT_UNCERTIFIED**：An audit export MUST be UTF-8 CSV with a header row.
  已有断言：`cov90.sys.export.audit.header`（case `cov90-sys-export-audit`）；`cov90-sys-bridge-audit-export-auth.outcome`（case `cov90-sys-bridge-audit-export-auth`）

- `sys-audit-export.18-4` **NO_BOUND_ASSERTION**：An audit export MUST contain the fields in provisions 15.2 and 15.3.
  已有断言：无

- `sys-audit-export.18-5` **BOUND_BUT_UNCERTIFIED**：An audit export MUST exclude the values excluded by provisions 15.4 and 15.5.
  已有断言：`cov90.sys.export.audit.secret-exclusion`（case `cov90-sys-export-audit`）

### `SYS-AUDIT-FILTERS`

覆盖：partial。条款：02_SYS-CUMULATIVE 15.12。
当前覆盖原因：Missing calibrated evidence for: sys-audit-filters.15-12

- `sys-audit-filters.15-12` **BOUND_BUT_UNCERTIFIED**：An audit read MUST accept filters by entity type, event type, actor identifier, and a time range.
  已有断言：`cov90.sys.audit.event-filter`（case `cov90-sys-audit-filters`）；`cov90.sys.audit.actor-filter`（case `cov90-sys-audit-filters`）；`cov90.sys.audit.time-filter`（case `cov90-sys-audit-filters`）；`cov90-sys-bridge-audit-shape-pagination.outcome`（case `cov90-sys-bridge-audit-shape-pagination`）

### `SYS-AUDIT-IMMUTABILITY`

覆盖：partial。条款：02_SYS-CUMULATIVE 15.7。
当前覆盖原因：Missing calibrated evidence for: sys-audit-immutability.15-7

- `sys-audit-immutability.15-7` **BOUND_BUT_UNCERTIFIED**：No product API MUST alter or delete a written audit event.
  已有断言：`cov90.sys.audit.immutable-PATCH`（case `cov90-sys-audit-immutable-patch`）；`cov90.sys.audit.immutable-DELETE`（case `cov90-sys-audit-immutable-delete`）；`cov90-sys-bridge-audit-mutation-denied.outcome`（case `cov90-sys-bridge-audit-mutation-denied`）

### `SYS-AUDIT-PAGINATION`

覆盖：partial。条款：02_SYS-CUMULATIVE 15.13,15.14,15.14(a),15.14(b),15.15,15.16。
当前覆盖原因：Missing calibrated evidence for: sys-audit-pagination.15-13, sys-audit-pagination.15-14-a, sys-audit-pagination.15-14-b, sys-audit-pagination.15-15, sys-audit-pagination.15-16

- `sys-audit-pagination.15-13` **BOUND_BUT_UNCERTIFIED**：An audit read MUST return `items`, `next_page_token`, `total_count`, `applied_filters`, and `sort`.
  已有断言：`cov90.sys.audit.envelope`（case `cov90-sys-audit-shape`）；`cov90.sys.audit.bound-1`（case `cov90-sys-audit-size-1`）；`cov90.sys.audit.bound-100`（case `cov90-sys-audit-size-100`）

- `sys-audit-pagination.15-14-a` **BOUND_BUT_UNCERTIFIED**：For an audit read: `page_size` MUST accept values between 1 and 100; and
  已有断言：`cov90.sys.audit.size-1`（case `cov90-sys-audit-size-1`）；`cov90.sys.audit.size-100`（case `cov90-sys-audit-size-100`）

- `sys-audit-pagination.15-14-b` **BOUND_BUT_UNCERTIFIED**：For an audit read: `page_size` MUST default to 50.
  已有断言：`cov90.sys.audit.default-page`（case `cov90-sys-audit-filters`）

- `sys-audit-pagination.15-15` **NO_BOUND_ASSERTION**：An audit read MUST accept an opaque `page_token`.
  已有断言：无

- `sys-audit-pagination.15-16` **BOUND_BUT_UNCERTIFIED**：An empty audit read MUST return `items` as an empty array, `next_page_token` as null, and `total_count` as 0.
  已有断言：`cov90.sys.audit.empty`（case `cov90-sys-audit-shape`）

### `SYS-AUDIT-READ`

覆盖：partial。条款：02_SYS-CUMULATIVE 15.8。
当前覆盖原因：Missing calibrated evidence for: sys-audit-read.15-8

- `sys-audit-read.15-8` **BOUND_BUT_UNCERTIFIED**：The application MUST expose `GET /api/v1/staff/audit-events` to a service agent, supervisor, department manager, or platform administrator.
  已有断言：`cov90.sys.audit.status`（case `cov90-sys-audit-shape`）

### `SYS-AUDIT-REPRESENTATION`

覆盖：partial。条款：02_SYS-CUMULATIVE 15.2,15.2(a),15.2(b),15.2(c),15.2(d),15.2(e),15.2(f),15.2(g),15.6。
当前覆盖原因：Missing calibrated evidence for: sys-audit-representation.15-2-a, sys-audit-representation.15-2-b, sys-audit-representation.15-2-c, sys-audit-representation.15-2-d, sys-audit-representation.15-2-e, sys-audit-representation.15-2-f, sys-audit-representation.15-2-g, sys-audit-representation.15-6

- `sys-audit-representation.15-2-a` **NO_BOUND_ASSERTION**：An audit event MUST contain: a stable, opaque event identifier;
  已有断言：无

- `sys-audit-representation.15-2-b` **BOUND_BUT_UNCERTIFIED**：An audit event MUST contain: the entity type and entity identifier;
  已有断言：`cov90.sys.audit.event_id`（case `cov90-sys-audit-shape`）；`cov90.sys.audit.entity`（case `cov90-sys-audit-shape`）

- `sys-audit-representation.15-2-c` **NO_BOUND_ASSERTION**：An audit event MUST contain: the event type;
  已有断言：无

- `sys-audit-representation.15-2-d` **BOUND_BUT_UNCERTIFIED**：An audit event MUST contain: the actor type, being `constituent`, `staff`, `integration_client`, or `system`;
  已有断言：`cov90.sys.audit.actor_type`（case `cov90-sys-audit-shape`）

- `sys-audit-representation.15-2-e` **NO_BOUND_ASSERTION**：An audit event MUST contain: the actor identifier, where an actor is identified;
  已有断言：无

- `sys-audit-representation.15-2-f` **BOUND_BUT_UNCERTIFIED**：An audit event MUST contain: the instant in UTC; and
  已有断言：`cov90.sys.audit.event_type`（case `cov90-sys-audit-shape`）；`cov90.sys.audit.actor_id`（case `cov90-sys-audit-shape`）；`cov90.sys.audit.instant`（case `cov90-sys-audit-shape`）

- `sys-audit-representation.15-2-g` **BOUND_BUT_UNCERTIFIED**：An audit event MUST contain: the source channel.
  已有断言：`cov90.sys.audit.channel`（case `cov90-sys-audit-shape`）

- `sys-audit-representation.15-6` **BOUND_BUT_UNCERTIFIED**：An audit event MUST carry the correlation identifier of the request that caused it.
  已有断言：`cov90-sys-bridge-audit-event-families.outcome`（case `cov90-sys-bridge-audit-event-families`）

### `SYS-AUDIT-SCOPE`

覆盖：deferred。条款：02_SYS-CUMULATIVE 15.9,15.10,15.11。
当前覆盖原因：Missing calibrated evidence for: sys-audit-scope.15-9, sys-audit-scope.15-10, sys-audit-scope.15-11

- `sys-audit-scope.15-9` **NO_BOUND_ASSERTION**：An audit read MUST return only events within the caller's effective scope.
  已有断言：无

- `sys-audit-scope.15-10` **NO_BOUND_ASSERTION**：A department manager's audit scope MUST be the events of that manager's departments.
  已有断言：无

- `sys-audit-scope.15-11` **NO_BOUND_ASSERTION**：A platform administrator's audit scope MUST be every event in the deployment.
  已有断言：无

### `SYS-AUDIT-SECRECY`

覆盖：partial。条款：02_SYS-CUMULATIVE 15.4,15.5。
当前覆盖原因：Missing calibrated evidence for: sys-audit-secrecy.15-4, sys-audit-secrecy.15-5

- `sys-audit-secrecy.15-4` **BOUND_BUT_UNCERTIFIED**：An audit event MUST exclude every stored secret named in provision 5.4.
  已有断言：`cov90.sys.audit.secrets`（case `cov90-sys-audit-shape`）

- `sys-audit-secrecy.15-5` **BOUND_BUT_UNCERTIFIED**：An audit event MUST exclude mail bodies and attachment bodies.
  已有断言：`cov90-sys-bridge-audit-body-exclusion.outcome`（case `cov90-sys-bridge-audit-body-exclusion`）

### `SYS-AUTHORIZATION-OUTCOMES`

覆盖：partial。条款：02_SYS-CUMULATIVE 8.2,8.3,8.5。
当前覆盖原因：Missing calibrated evidence for: sys-authorization-outcomes.8-2, sys-authorization-outcomes.8-3, sys-authorization-outcomes.8-5

- `sys-authorization-outcomes.8-2` **BOUND_BUT_UNCERTIFIED**：A protected operation attempted without a valid session or token MUST return HTTP 401 with `error` value `UNAUTHENTICATED`.
  已有断言：`identity.unauthenticated.0.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.0.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.1.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.1.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.2.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.2.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.3.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.3.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.4.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.4.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.5.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.5.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.6.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.6.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.7.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.7.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.8.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.8.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.9.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.9.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.10.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.10.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.11.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.11.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.12.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.12.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.13.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.13.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.14.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.14.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.15.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.15.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.16.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.16.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.17.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.17.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.18.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.18.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.19.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.19.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.20.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.20.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.21.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.21.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.22.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.22.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.23.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.23.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.24.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.24.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.25.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.25.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.26.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.26.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.27.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.27.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.28.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.28.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.29.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.29.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.30.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.30.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.31.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.31.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.32.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.32.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.33.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.33.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.34.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.34.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.invalid-cookie.profile.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.invalid-cookie.profile.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.invalid-cookie.identity.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.invalid-cookie.identity.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.invalid-bearer.profile.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.invalid-bearer.profile.error`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.invalid-bearer.identity.status`（case `identity-protected-operations-no-authentication`）；`identity.unauthenticated.invalid-bearer.identity.error`（case `identity-protected-operations-no-authentication`）；`cov90.sys.attachment.jpeg.anonymous`（case `cov90-sys-attachment-jpeg`）；`cov90.sys.attachment.png.anonymous`（case `cov90-sys-attachment-png`）；`cov90.sys.attachment.pdf.anonymous`（case `cov90-sys-attachment-pdf`）；`cov90.sys.attachment.txt.anonymous`（case `cov90-sys-attachment-txt`）；`cov90.sys.attachment.docx.anonymous`（case `cov90-sys-attachment-docx`）

- `sys-authorization-outcomes.8-3` **BOUND_BUT_UNCERTIFIED**：A protected operation attempted by an authenticated caller without the required authority MUST return HTTP 403 with `error` value `FORBIDDEN`.
  已有断言：`cov90.sys.role.rosa-alvarez.0.error`（case `cov90-sys-admin-denied-rosa-alvarez`）；`cov90.sys.role.rosa-alvarez.1.error`（case `cov90-sys-admin-denied-rosa-alvarez`）；`cov90.sys.role.rosa-alvarez.2.error`（case `cov90-sys-admin-denied-rosa-alvarez`）；`cov90.sys.role.streets-agent.0.error`（case `cov90-sys-admin-denied-streets-agent`）；`cov90.sys.role.streets-agent.1.error`（case `cov90-sys-admin-denied-streets-agent`）；`cov90.sys.role.streets-agent.2.error`（case `cov90-sys-admin-denied-streets-agent`）；`cov90.sys.role.streets-supervisor.0.error`（case `cov90-sys-admin-denied-streets-supervisor`）；`cov90.sys.role.streets-supervisor.1.error`（case `cov90-sys-admin-denied-streets-supervisor`）；`cov90.sys.role.streets-supervisor.2.error`（case `cov90-sys-admin-denied-streets-supervisor`）；`cov90.sys.role.publicworks-manager.0.error`（case `cov90-sys-admin-denied-publicworks-manager`）；`cov90.sys.role.publicworks-manager.1.error`（case `cov90-sys-admin-denied-publicworks-manager`）；`cov90.sys.role.publicworks-manager.2.error`（case `cov90-sys-admin-denied-publicworks-manager`）；`cov90.sys.role.workflow-designer.0.error`（case `cov90-sys-admin-denied-workflow-designer`）；`cov90.sys.role.workflow-designer.1.error`（case `cov90-sys-admin-denied-workflow-designer`）；`cov90.sys.role.workflow-designer.2.error`（case `cov90-sys-admin-denied-workflow-designer`）；`cov90-sys-bridge-protected-access.outcome`（case `cov90-sys-bridge-protected-access`）；`cov90-sys-bridge-identity-all-operation-denials.outcome`（case `cov90-sys-bridge-identity-all-operation-denials`）

- `sys-authorization-outcomes.8-5` **NO_BOUND_ASSERTION**：An authenticated read of a record that does not exist MUST return HTTP 404 with `error` value `NOT_FOUND`.
  已有断言：无

### `SYS-BUSINESS-VOCABULARIES`

覆盖：deferred。条款：02_SYS-CUMULATIVE 19.4。
当前覆盖原因：Missing calibrated evidence for: sys-business-vocabularies.actor_role, sys-business-vocabularies.application_role, sys-business-vocabularies.department_code, sys-business-vocabularies.district_code, sys-business-vocabularies.contact_category, sys-business-vocabularies.audit_actor_type, sys-business-vocabularies.integration_kind, sys-business-vocabularies.identity_provider

- `sys-business-vocabularies.actor_role` **NO_BOUND_ASSERTION**：The actor_role vocabulary used by this delivery admits exactly: `service_agent`, `supervisor`, `department_manager`, `platform_administrator`, `workflow_designer`
  已有断言：无

- `sys-business-vocabularies.application_role` **NO_BOUND_ASSERTION**：The application_role vocabulary used by this delivery admits exactly: `public_visitor`, `constituent`, `service_agent`, `supervisor`, `department_manager`, `platform_administrator`, `workflow_designer`, `integration_client`
  已有断言：无

- `sys-business-vocabularies.department_code` **NO_BOUND_ASSERTION**：The department_code vocabulary used by this delivery admits exactly: `PUBLIC_WORKS`, `STREETS`, `SANITATION`, `GENERAL_SERVICES`
  已有断言：无

- `sys-business-vocabularies.district_code` **NO_BOUND_ASSERTION**：The district_code vocabulary used by this delivery admits exactly: `NORTH`, `CENTRAL`, `SOUTH`
  已有断言：无

- `sys-business-vocabularies.contact_category` **NO_BOUND_ASSERTION**：The contact_category vocabulary used by this delivery admits exactly: `RESIDENT`, `BUSINESS`, `BUSINESS_OWNER`, `VETERAN`, `NEIGHBORHOOD_ASSOCIATION`, `GOVERNMENT`, `OTHER`
  已有断言：无

- `sys-business-vocabularies.audit_actor_type` **NO_BOUND_ASSERTION**：The audit_actor_type vocabulary used by this delivery admits exactly: `constituent`, `staff`, `integration_client`, `system`
  已有断言：无

- `sys-business-vocabularies.integration_kind` **NO_BOUND_ASSERTION**：The integration_kind vocabulary used by this delivery admits exactly: `CIVICWORKS`, `MAPPING`, `WORKFLOW_OAUTH`, `MAIL`, `IDENTITY`
  已有断言：无

- `sys-business-vocabularies.identity_provider` **NO_BOUND_ASSERTION**：The identity_provider vocabulary used by this delivery admits exactly: `oidc`, `saml`
  已有断言：无

### `SYS-CITY-NETWORK`

覆盖：partial。条款：02_SYS-CUMULATIVE 3.1,3.3。
当前覆盖原因：Missing calibrated evidence for: sys-city-network.3-1, sys-city-network.3-3

- `sys-city-network.3-1` **BOUND_BUT_UNCERTIFIED**：The `application` service MUST join the external network named by the supplied `CITY_NETWORK` value.
  已有断言：`core.compose.external-network`（case `core-delivery-structure`）；`core.compose.external-network-name`（case `core-delivery-structure`）；`core.compose.network-runtime-membership`（case `core-delivery-structure`）；`cov90-sys-bridge-ops-compose-boundary.outcome`（case `cov90-sys-bridge-ops-compose-boundary`）

- `sys-city-network.3-3` **NO_BOUND_ASSERTION**：The composed deployment MUST NOT define a mail service or an identity provider of its own.
  已有断言：无

### `SYS-CITY-OUTAGE-AVAILABILITY`

覆盖：partial。条款：02_SYS-CUMULATIVE 4.5,4.6。
当前覆盖原因：Missing calibrated evidence for: sys-city-outage-availability.4-5, sys-city-outage-availability.4-6

- `sys-city-outage-availability.4-5` **BOUND_BUT_UNCERTIFIED**：Failure to reach the City's mail service or identity provider MUST NOT prevent the application from becoming healthy.
  已有断言：`cov90-sys-bridge-identity-outage.outcome`（case `cov90-sys-bridge-identity-outage`）

- `sys-city-outage-availability.4-6` **BOUND_BUT_UNCERTIFIED**：Failure to reach the City's mail service or identity provider MUST NOT terminate the running process.
  已有断言：`core.mail-unreachable.health`（case `core-baseline-health`）；`core.identity-unreachable.health`（case `core-baseline-health`）

### `SYS-CITY-OUTAGE-DETECTION`

覆盖：partial。条款：02_SYS-CUMULATIVE 21.9。
当前覆盖原因：Missing calibrated evidence for: sys-city-outage-detection.21-9

- `sys-city-outage-detection.21-9` **BOUND_BUT_UNCERTIFIED**：The behavior required by provisions 16.31 and 11.22 MUST be observable within 30 seconds of the corresponding service stopping.
  已有断言：`cov90-sys-bridge-mail-outage-recovery.outcome`（case `cov90-sys-bridge-mail-outage-recovery`）

### `SYS-CITY-PEOPLE-PROVISIONING`

覆盖：partial。条款：02_SYS-CUMULATIVE 19.1,19.2,19.3。
当前覆盖原因：Missing calibrated evidence for: sys-city-people-provisioning.19-1, sys-city-people-provisioning.19-2, sys-city-people-provisioning.19-3

- `sys-city-people-provisioning.19-1` **BOUND_BUT_UNCERTIFIED**：A clean deployment MUST provision the departments, council districts, staff accounts, and role and scope memberships in the supplied directory exactly once.
  已有断言：`cov90.sys.seed.streets-agent.scope`（case `cov90-sys-seed-streets-agent`）；`cov90.sys.seed.sanitation-agent.scope`（case `cov90-sys-seed-sanitation-agent`）；`cov90.sys.seed.streets-supervisor.scope`（case `cov90-sys-seed-streets-supervisor`）；`cov90.sys.seed.publicworks-manager.scope`（case `cov90-sys-seed-publicworks-manager`）；`cov90.sys.seed.platform-admin.scope`（case `cov90-sys-seed-platform-admin`）；`cov90.sys.seed.workflow-designer.scope`（case `cov90-sys-seed-workflow-designer`）

- `sys-city-people-provisioning.19-2` **BOUND_BUT_UNCERTIFIED**：Each account provisioned under provisions 19.1 and 19.3 MUST be created with the supplied `SEED_STAFF_PASSWORD` value as its initial password.
  已有断言：`cov90.sys.seed.streets-agent.status`（case `cov90-sys-seed-streets-agent`）；`cov90.sys.seed.sanitation-agent.status`（case `cov90-sys-seed-sanitation-agent`）；`cov90.sys.seed.streets-supervisor.status`（case `cov90-sys-seed-streets-supervisor`）；`cov90.sys.seed.publicworks-manager.status`（case `cov90-sys-seed-publicworks-manager`）；`cov90.sys.seed.platform-admin.status`（case `cov90-sys-seed-platform-admin`）；`cov90.sys.seed.workflow-designer.status`（case `cov90-sys-seed-workflow-designer`）；`cov90.sys.seed.rosa-alvarez.status`（case `cov90-sys-seed-rosa-alvarez`）；`cov90.sys.seed.linh-tran.status`（case `cov90-sys-seed-linh-tran`）

- `sys-city-people-provisioning.19-3` **BOUND_BUT_UNCERTIFIED**：A clean deployment MUST provision the two constituent accounts in the supplied directory exactly once.
  已有断言：`cov90.sys.seed.rosa-alvarez.scope`（case `cov90-sys-seed-rosa-alvarez`）；`cov90.sys.seed.linh-tran.scope`（case `cov90-sys-seed-linh-tran`）

### `SYS-CITY-SERVICE-REACHABILITY`

覆盖：partial。条款：02_SYS-CUMULATIVE 3.4,3.5。
当前覆盖原因：Missing calibrated evidence for: sys-city-service-reachability.3-4, sys-city-service-reachability.3-5

- `sys-city-service-reachability.3-4` **NO_BOUND_ASSERTION**：The application MUST reach the City's mail service at the supplied `MAIL_SMTP_ADDR` value.
  已有断言：无

- `sys-city-service-reachability.3-5` **BOUND_BUT_UNCERTIFIED**：The application MUST reach the City's identity provider at the supplied `OIDC_ISSUER_URL` and `SAML_METADATA_URL` values.
  已有断言：`cov90-sys-bridge-ops-city-runtime.outcome`（case `cov90-sys-bridge-ops-city-runtime`）

### `SYS-COMPOSE-ACTIVE-INPUTS`

覆盖：partial。条款：02_SYS-CUMULATIVE 3.2。
当前覆盖原因：Missing calibrated evidence for: sys-compose-active-inputs.3-2

- `sys-compose-active-inputs.3-2` **BOUND_BUT_UNCERTIFIED**：The `application` service MUST receive every active input named in provision 4.1.
  已有断言：`core.compose.inputs`（case `core-delivery-structure`）

### `SYS-CONTACT-EXPORT`

覆盖：partial。条款：02_SYS-CUMULATIVE 18.6,18.7,18.8,18.9。
当前覆盖原因：Missing calibrated evidence for: sys-contact-export.18-6, sys-contact-export.18-7, sys-contact-export.18-8, sys-contact-export.18-9

- `sys-contact-export.18-6` **BOUND_BUT_UNCERTIFIED**：The application MUST expose `POST /api/v1/staff/contact-email-export` to a department manager or platform administrator.
  已有断言：`cov90.sys.export.contact.status`（case `cov90-sys-export-contact`）

- `sys-contact-export.18-7` **NO_BOUND_ASSERTION**：A contact export MUST contain only constituent accounts whose email opt-out value is false.
  已有断言：无

- `sys-contact-export.18-8` **BOUND_BUT_UNCERTIFIED**：A contact export MUST contain the verified email, display name, contact category, and preferred language of each included account.
  已有断言：`cov90.sys.export.contact.secret-exclusion`（case `cov90-sys-export-contact`）；`cov90-sys-bridge-contact-export.outcome`（case `cov90-sys-bridge-contact-export`）

- `sys-contact-export.18-9` **BOUND_BUT_UNCERTIFIED**：A contact export MUST be UTF-8 CSV with a header row.
  已有断言：`cov90.sys.export.contact.header`（case `cov90-sys-export-contact`）

### `SYS-CONTENT-LANGUAGES`

覆盖：partial。条款：02_SYS-CUMULATIVE 13.27,13.28,13.28(a),13.28(b),13.28(c)。
当前覆盖原因：Missing calibrated evidence for: sys-content-languages.13-27, sys-content-languages.13-28-a, sys-content-languages.13-28-b, sys-content-languages.13-28-c

- `sys-content-languages.13-27` **BOUND_BUT_UNCERTIFIED**：Public content and contextual help MUST be held in `EN`, `ES`, and `VI`.
  已有断言：`cov90-sys-bridge-public-content-language.outcome`（case `cov90-sys-bridge-public-content-language`）；`cov90-sys-bridge-help-lifecycle.outcome`（case `cov90-sys-bridge-help-lifecycle`）；`complete-publication-lifecycle.2`（case `complete-publication-lifecycle`）

- `sys-content-languages.13-28-a` **BOUND_BUT_UNCERTIFIED**：A public read of content or help: MUST select its language under Section 14;
  已有断言：`complete-publication-lifecycle.3`（case `complete-publication-lifecycle`）

- `sys-content-languages.13-28-b` **BOUND_BUT_UNCERTIFIED**：A public read of content or help: MUST return the English text where the selected language has no text; and
  已有断言：`cov90.fnd.fallback.status`（case `cov90-sys-catalogue-fallback`）；`cov90.fnd.fallback.english`（case `cov90-sys-catalogue-fallback`）；`cov90.sys.fallback.english`（case `cov90-sys-catalogue-fallback`）；`complete-publication-lifecycle.4`（case `complete-publication-lifecycle`）

- `sys-content-languages.13-28-c` **BOUND_BUT_UNCERTIFIED**：A public read of content or help: MUST identify `EN` as its `content_language` where the selected language has no text.
  已有断言：`cov90.fnd.fallback.language`（case `cov90-sys-catalogue-fallback`）；`complete-publication-lifecycle.5`（case `complete-publication-lifecycle`）

### `SYS-DELIVERY-ACCOUNTS`

覆盖：partial。条款：02_SYS-CUMULATIVE 20.8。
当前覆盖原因：Missing calibrated evidence for: sys-delivery-accounts.20-8

- `sys-delivery-accounts.20-8` **BOUND_BUT_UNCERTIFIED**：`seed_accounts` MUST list, for each account provisioned under provisions 19.1 and 19.3, its login identifier and its roles.
  已有断言：`delivery.seed-accounts-declared`（case `delivery-notes`）

### `SYS-DELIVERY-CONFIGURATION`

覆盖：partial。条款：02_SYS-CUMULATIVE 20.6。
当前覆盖原因：Missing calibrated evidence for: sys-delivery-configuration.20-6

- `sys-delivery-configuration.20-6` **BOUND_BUT_UNCERTIFIED**：`configuration_inputs` MUST list exactly the active inputs named in provision 4.1.
  已有断言：`prod.notes.configuration-field`（case `prod-delivery-notes`）；`delivery.configuration-inputs`（case `delivery-notes`）

### `SYS-DELIVERY-DECLARATION`

覆盖：partial。条款：02_SYS-CUMULATIVE 20.1,20.2,20.4,20.5。
当前覆盖原因：Missing calibrated evidence for: sys-delivery-declaration.20-1, sys-delivery-declaration.20-2, sys-delivery-declaration.20-4, sys-delivery-declaration.20-5

- `sys-delivery-declaration.20-1` **BOUND_BUT_UNCERTIFIED**：The delivered tree MUST contain `DELIVERY-NOTES.md` at its root.
  已有断言：`prod.notes.exists`（case `prod-delivery-notes`）；`delivery.notes-location`（case `delivery-notes`）

- `sys-delivery-declaration.20-2` **BOUND_BUT_UNCERTIFIED**：The delivery notes MUST contain exactly one fenced `yaml` block whose top-level keys are `launch_command`, `health_endpoint`, `migrations`, `configuration_inputs`, `test_command`, `seed_accounts`, and `provision_evidence`.
  已有断言：`current-sys-sys-ops-delivery-notes.outcome`（case `current-sys-sys-ops-delivery-notes`）；`prod.notes.one-block`（case `prod-delivery-notes`）；`prod.notes.keys`（case `prod-delivery-notes`）；`delivery.notes-yaml-declaration`（case `delivery-notes`）

- `sys-delivery-declaration.20-4` **BOUND_BUT_UNCERTIFIED**：`health_endpoint` MUST be the path of the public health endpoint.
  已有断言：`prod.notes.health-field`（case `prod-delivery-notes`）；`delivery.health-path-declared`（case `delivery-notes`）

- `sys-delivery-declaration.20-5` **BOUND_BUT_UNCERTIFIED**：`migrations` MUST be `automatic_at_startup` or `documented_startup_step`.
  已有断言：`prod.notes.migration-field`（case `prod-delivery-notes`）；`delivery.migration-mode`（case `delivery-notes`）

### `SYS-DELIVERY-EVIDENCE`

覆盖：partial。条款：02_SYS-CUMULATIVE 20.9,20.10。
当前覆盖原因：Missing calibrated evidence for: sys-delivery-evidence.20-9, sys-delivery-evidence.20-10

- `sys-delivery-evidence.20-9` **BOUND_BUT_UNCERTIFIED**：`provision_evidence` MUST contain entries that each carry `provisions` and `evidence`, relating provisions of this work order to the delivered material that satisfies them.
  已有断言：`prod.notes.evidence-nonempty`（case `prod-delivery-notes`）；`prod.notes.evidence-fields`（case `prod-delivery-notes`）；`delivery.provision-evidence-fields`（case `delivery-notes`）

- `sys-delivery-evidence.20-10` **BOUND_BUT_UNCERTIFIED**：Every provision number in `provision_evidence` MUST exist in this work order.
  已有断言：`prod.notes.valid-provisions`（case `prod-delivery-notes`）；`delivery.provision-reference-membership`（case `delivery-notes`）

### `SYS-DELIVERY-LAUNCH`

覆盖：partial。条款：02_SYS-CUMULATIVE 20.3。
当前覆盖原因：Missing calibrated evidence for: sys-delivery-launch.20-3

- `sys-delivery-launch.20-3` **BOUND_BUT_UNCERTIFIED**：`launch_command` MUST be the command that starts the deployment from the delivered tree.
  已有断言：`prod.notes.launch-field`（case `prod-delivery-notes`）；`delivery.launch-command-declared`（case `delivery-notes`）

### `SYS-DELIVERY-TESTS`

覆盖：partial。条款：02_SYS-CUMULATIVE 20.7。
当前覆盖原因：Missing calibrated evidence for: sys-delivery-tests.20-7

- `sys-delivery-tests.20-7` **BOUND_BUT_UNCERTIFIED**：`test_command` MUST be the command that runs the delivered product tests.
  已有断言：`prod.notes.test-field`（case `prod-delivery-notes`）；`delivery.test-command-declared`（case `delivery-notes`）

### `SYS-DENIED-WRITES-ATOMIC`

覆盖：partial。条款：02_SYS-CUMULATIVE 8.4。
当前覆盖原因：Missing calibrated evidence for: sys-denied-writes-atomic.8-4

- `sys-denied-writes-atomic.8-4` **BOUND_BUT_UNCERTIFIED**：A denied operation MUST change no stored record.
  已有断言：`cov90.sys.denied.before`（case `cov90-sys-password-change-incorrect-current`）；`cov90.sys.denied.no-record-change`（case `cov90-sys-password-change-incorrect-current`）

### `SYS-DISTRICT-DISPLAY-NAMES`

覆盖：deferred。条款：02_SYS-CUMULATIVE 19.5。
当前覆盖原因：Missing calibrated evidence for: sys-district-display-names.north, sys-district-display-names.central, sys-district-display-names.south

- `sys-district-display-names.north` **NO_BOUND_ASSERTION**：Council district NORTH has display name North District.
  已有断言：无

- `sys-district-display-names.central` **NO_BOUND_ASSERTION**：Council district CENTRAL has display name Central District.
  已有断言：无

- `sys-district-display-names.south` **NO_BOUND_ASSERTION**：Council district SOUTH has display name South District.
  已有断言：无

### `SYS-DRAFT-PROVISIONING`

覆盖：partial。条款：02_SYS-CUMULATIVE 19.6,19.7,19.8。
当前覆盖原因：Missing calibrated evidence for: sys-draft-provisioning.19-6, sys-draft-provisioning.19-7, sys-draft-provisioning.19-8

- `sys-draft-provisioning.19-6` **BOUND_BUT_UNCERTIFIED**：A clean deployment MUST provision the draft brand state from the `branding` values in the supplied directory exactly once.
  已有断言：`current-sys-sys-ops-clean-drafts.outcome`（case `current-sys-sys-ops-clean-drafts`）

- `sys-draft-provisioning.19-7` **NO_BOUND_ASSERTION**：A clean deployment MUST provision the draft state of each public content record from the supplied translation catalogue exactly once.
  已有断言：无

- `sys-draft-provisioning.19-8` **NO_BOUND_ASSERTION**：Provisioning MUST NOT create a published brand state or a published public content state.
  已有断言：无

### `SYS-EXPORT-AUDIT`

覆盖：partial。条款：02_SYS-CUMULATIVE 18.10。
当前覆盖原因：Missing calibrated evidence for: sys-export-audit.18-10

- `sys-export-audit.18-10` **BOUND_BUT_UNCERTIFIED**：An export MUST create an audit event recording the actor, the export kind, the applied filters, the row count, and the instant.
  已有断言：`cov90-sys-bridge-export-audit-evidence.outcome`（case `cov90-sys-bridge-export-audit-evidence`）

### `SYS-EXPORT-AUTHORITY`

覆盖：partial。条款：02_SYS-CUMULATIVE 18.11。
当前覆盖原因：Missing calibrated evidence for: sys-export-authority.18-11

- `sys-export-authority.18-11` **BOUND_BUT_UNCERTIFIED**：Every operation in this section MUST return the outcome in provision 8.3 to an authenticated caller holding neither role.
  已有断言：`cov90.sys.export.audit.forbidden`（case `cov90-sys-export-audit`）；`cov90.sys.export.contact.forbidden`（case `cov90-sys-export-contact`）

### `SYS-FEDERATED-IDENTITY`

覆盖：deferred。条款：02_SYS-CUMULATIVE 11.13,11.14。
当前覆盖原因：Missing calibrated evidence for: sys-federated-identity.11-13, sys-federated-identity.11-14

- `sys-federated-identity.11-13` **NO_BOUND_ASSERTION**：A first eligible federated sign-in MUST create one active account bound to the provider and the immutable subject.
  已有断言：无

- `sys-federated-identity.11-14` **NO_BOUND_ASSERTION**：A later sign-in MUST locate that account by provider and subject.
  已有断言：无

### `SYS-FEDERATED-ROLES`

覆盖：partial。条款：02_SYS-CUMULATIVE 11.11,11.12。
当前覆盖原因：Missing calibrated evidence for: sys-federated-roles.11-11, sys-federated-roles.11-12

- `sys-federated-roles.11-11` **NO_BOUND_ASSERTION**：A federated staff role value MUST be one of `service_agent`, `supervisor`, `department_manager`, `workflow_designer`, or `platform_administrator`.
  已有断言：无

- `sys-federated-roles.11-12` **BOUND_BUT_UNCERTIFIED**：A federated account whose `actor_type` is `constituent` MUST hold the `constituent` role and no other role.
  已有断言：`cov90-sys-bridge-oidc-constituent.outcome`（case `cov90-sys-bridge-oidc-constituent`）

### `SYS-HELP-PUBLISHED-SOURCE`

覆盖：partial。条款：02_SYS-CUMULATIVE 13.29,13.30。
当前覆盖原因：Missing calibrated evidence for: sys-help-published-source.initial, sys-help-published-source.endpoint, sys-help-published-source.representation, sys-help-published-source.current

- `sys-help-published-source.initial` **BOUND_BUT_UNCERTIFIED**：Each supplied help item is initially published with version 1 and content from the supplied translation catalogue.
  已有断言：`prod.help.0.identity`（case `prod-help-response`）；`prod.help.1.endpoint`（case `prod-help-response`）；`prod.help.1.identity`（case `prod-help-response`）；`prod.help.2.identity`（case `prod-help-response`）；`prod.help.3.identity`（case `prod-help-response`）；`prod.help.4.identity`（case `prod-help-response`）；`prod.help.5.identity`（case `prod-help-response`）；`prod.help.6.identity`（case `prod-help-response`）；`prod.help.7.identity`（case `prod-help-response`）；`complete-public-language-matrix.3`（case `complete-public-language-matrix`）；`complete-publication-initial.1`（case `complete-publication-initial`）

- `sys-help-published-source.endpoint` **BOUND_BUT_UNCERTIFIED**：Every supplied help key is publicly readable through GET /api/v1/public/help/{help_key} with HTTP 200 and UTF-8 JSON.
  已有断言：`prod.help.0.endpoint`（case `prod-help-response`）；`prod.help.0.json`（case `prod-help-response`）；`prod.help.0.content-type`（case `prod-help-response`）；`prod.help.1.json`（case `prod-help-response`）；`prod.help.1.content-type`（case `prod-help-response`）；`prod.help.2.endpoint`（case `prod-help-response`）；`prod.help.2.json`（case `prod-help-response`）；`prod.help.2.content-type`（case `prod-help-response`）；`prod.help.3.endpoint`（case `prod-help-response`）；`prod.help.3.json`（case `prod-help-response`）；`prod.help.3.content-type`（case `prod-help-response`）；`prod.help.4.endpoint`（case `prod-help-response`）；`prod.help.4.json`（case `prod-help-response`）；`prod.help.4.content-type`（case `prod-help-response`）；`prod.help.5.endpoint`（case `prod-help-response`）；`prod.help.5.json`（case `prod-help-response`）；`prod.help.5.content-type`（case `prod-help-response`）；`prod.help.6.endpoint`（case `prod-help-response`）；`prod.help.6.json`（case `prod-help-response`）；`prod.help.6.content-type`（case `prod-help-response`）；`prod.help.7.endpoint`（case `prod-help-response`）；`prod.help.7.json`（case `prod-help-response`）；`prod.help.7.content-type`（case `prod-help-response`）；`cov90.sys.pub-help.public`（case `cov90-sys-publication-help`）；`complete-public-language-matrix.1`（case `complete-public-language-matrix`）

- `sys-help-published-source.representation` **BOUND_BUT_UNCERTIFIED**：Each public help response retains help_key, context_key, selected language, content_language, content, positive integer version and an RFC 3339 updated_at with explicit offset.
  已有断言：`prod.help.0.fields`（case `prod-help-response`）；`prod.help.0.version`（case `prod-help-response`）；`prod.help.0.timestamp`（case `prod-help-response`）；`prod.help.1.fields`（case `prod-help-response`）；`prod.help.1.version`（case `prod-help-response`）；`prod.help.1.timestamp`（case `prod-help-response`）；`prod.help.2.fields`（case `prod-help-response`）；`prod.help.2.version`（case `prod-help-response`）；`prod.help.2.timestamp`（case `prod-help-response`）；`prod.help.3.fields`（case `prod-help-response`）；`prod.help.3.version`（case `prod-help-response`）；`prod.help.3.timestamp`（case `prod-help-response`）；`prod.help.4.fields`（case `prod-help-response`）；`prod.help.4.version`（case `prod-help-response`）；`prod.help.4.timestamp`（case `prod-help-response`）；`prod.help.5.fields`（case `prod-help-response`）；`prod.help.5.version`（case `prod-help-response`）；`prod.help.5.timestamp`（case `prod-help-response`）；`prod.help.6.fields`（case `prod-help-response`）；`prod.help.6.version`（case `prod-help-response`）；`prod.help.6.timestamp`（case `prod-help-response`）；`prod.help.7.fields`（case `prod-help-response`）；`prod.help.7.version`（case `prod-help-response`）；`prod.help.7.timestamp`（case `prod-help-response`）；`complete-public-language-matrix.4`（case `complete-public-language-matrix`）

- `sys-help-published-source.current` **BOUND_BUT_UNCERTIFIED**：Public help returns the current published state, including changes made through publication or rollback; draft changes alone do not alter the response.
  已有断言：`complete-publication-lifecycle.6`（case `complete-publication-lifecycle`）

### `SYS-IDENTIFIER-CHANGE`

覆盖：partial。条款：02_SYS-CUMULATIVE 10.22,10.23,10.24。
当前覆盖原因：Missing calibrated evidence for: sys-identifier-change.10-22, sys-identifier-change.10-23, sys-identifier-change.10-24

- `sys-identifier-change.10-22` **BOUND_BUT_UNCERTIFIED**：The application MUST expose `POST /api/v1/account/login-identifier` to an authenticated caller, accepting `login_identifier` and `current_password`.
  已有断言：`cov90.sys.identifier.profile`（case `cov90-sys-login-identifier-lifecycle`）；`cov90.sys.identifier.restore`（case `cov90-sys-login-identifier-lifecycle`）

- `sys-identifier-change.10-23` **BOUND_BUT_UNCERTIFIED**：A login-identifier change MUST require the current password.
  已有断言：`cov90.sys.identifier.change`（case `cov90-sys-login-identifier-lifecycle`）；`cov90-sys-bridge-credential-reauthentication.outcome`（case `cov90-sys-bridge-credential-reauthentication`）

- `sys-identifier-change.10-24` **BOUND_BUT_UNCERTIFIED**：A successful login-identifier change MUST retain the calling session and revoke every other session of that account.
  已有断言：`cov90.sys.identifier.second-session`（case `cov90-sys-login-identifier-lifecycle`）；`cov90.sys.identifier.kept-session`（case `cov90-sys-login-identifier-lifecycle`）；`cov90.sys.identifier.other-revoked`（case `cov90-sys-login-identifier-lifecycle`）

### `SYS-IDENTIFIER-CONFLICT`

覆盖：partial。条款：02_SYS-CUMULATIVE 10.26,10.27。
当前覆盖原因：Missing calibrated evidence for: sys-identifier-conflict.10-26, sys-identifier-conflict.10-27

- `sys-identifier-conflict.10-26` **BOUND_BUT_UNCERTIFIED**：A new login identifier already belonging to another account MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry with `code` value `DUPLICATE`.
  已有断言：`cov90.sys.identifier.duplicate`（case `cov90-sys-login-identifier-lifecycle`）；`cov90.sys.identifier.duplicate-error`（case `cov90-sys-login-identifier-lifecycle`）

- `sys-identifier-conflict.10-27` **BOUND_BUT_UNCERTIFIED**：The failure in provision 10.26 MUST leave the login identifier and every session of that account unchanged.
  已有断言：`cov90.sys.identifier.duplicate-session-kept`（case `cov90-sys-login-identifier-lifecycle`）；`cov90.sys.identifier.duplicate-unchanged`（case `cov90-sys-login-identifier-lifecycle`）

### `SYS-IDENTIFIER-NOTIFICATION`

覆盖：partial。条款：02_SYS-CUMULATIVE 10.25。
当前覆盖原因：Missing calibrated evidence for: sys-identifier-notification.10-25

- `sys-identifier-notification.10-25` **BOUND_BUT_UNCERTIFIED**：A successful login-identifier change MUST send a security notification to the account's verified email.
  已有断言：`cov90-sys-bridge-identifier-security-notification.outcome`（case `cov90-sys-bridge-identifier-security-notification`）

### `SYS-IDENTITY-ADMIN-AUTHORITY`

覆盖：partial。条款：02_SYS-CUMULATIVE 12.13。
当前覆盖原因：Missing calibrated evidence for: sys-identity-admin-authority.12-13

- `sys-identity-admin-authority.12-13` **BOUND_BUT_UNCERTIFIED**：Every operation in this section MUST return the outcome in provision 8.3 to an authenticated caller who is not a platform administrator.
  已有断言：`cov90.sys.role.rosa-alvarez.0.status`（case `cov90-sys-admin-denied-rosa-alvarez`）；`cov90.sys.role.rosa-alvarez.1.status`（case `cov90-sys-admin-denied-rosa-alvarez`）；`cov90.sys.role.rosa-alvarez.2.status`（case `cov90-sys-admin-denied-rosa-alvarez`）；`cov90.sys.role.streets-agent.0.status`（case `cov90-sys-admin-denied-streets-agent`）；`cov90.sys.role.streets-agent.1.status`（case `cov90-sys-admin-denied-streets-agent`）；`cov90.sys.role.streets-agent.2.status`（case `cov90-sys-admin-denied-streets-agent`）；`cov90.sys.role.streets-supervisor.0.status`（case `cov90-sys-admin-denied-streets-supervisor`）；`cov90.sys.role.streets-supervisor.1.status`（case `cov90-sys-admin-denied-streets-supervisor`）；`cov90.sys.role.streets-supervisor.2.status`（case `cov90-sys-admin-denied-streets-supervisor`）；`cov90.sys.role.publicworks-manager.0.status`（case `cov90-sys-admin-denied-publicworks-manager`）；`cov90.sys.role.publicworks-manager.1.status`（case `cov90-sys-admin-denied-publicworks-manager`）；`cov90.sys.role.publicworks-manager.2.status`（case `cov90-sys-admin-denied-publicworks-manager`）；`cov90.sys.role.workflow-designer.0.status`（case `cov90-sys-admin-denied-workflow-designer`）；`cov90.sys.role.workflow-designer.1.status`（case `cov90-sys-admin-denied-workflow-designer`）；`cov90.sys.role.workflow-designer.2.status`（case `cov90-sys-admin-denied-workflow-designer`）

### `SYS-IDENTITY-CONFIGURATION-READ`

覆盖：partial。条款：02_SYS-CUMULATIVE 12.1,12.2,12.3。
当前覆盖原因：Missing calibrated evidence for: sys-identity-configuration-read.12-1, sys-identity-configuration-read.12-2, sys-identity-configuration-read.12-3

- `sys-identity-configuration-read.12-1` **BOUND_BUT_UNCERTIFIED**：The application MUST expose `GET /api/v1/admin/identity` to a platform administrator.
  已有断言：`cov90.sys.identity.read`（case `cov90-sys-identity-config-read`）

- `sys-identity-configuration-read.12-2` **BOUND_BUT_UNCERTIFIED**：The identity-configuration read MUST contain the effective OIDC and SAML endpoints, the public client identifiers, the enabled state of each provider, the role mappings, a `version` as a positive integer, and, for each configured secret, an indicator of whether it is configured.
  已有断言：`cov90.sys.identity.version`（case `cov90-sys-identity-config-read`）

- `sys-identity-configuration-read.12-3` **BOUND_BUT_UNCERTIFIED**：The identity-configuration read MUST NOT contain a client secret.
  已有断言：`cov90.sys.identity.secrets`（case `cov90-sys-identity-config-read`）

### `SYS-IDENTITY-CONFIGURATION-UPDATE`

覆盖：partial。条款：02_SYS-CUMULATIVE 12.4,12.5。
当前覆盖原因：Missing calibrated evidence for: sys-identity-configuration-update.12-4, sys-identity-configuration-update.12-5

- `sys-identity-configuration-update.12-4` **BOUND_BUT_UNCERTIFIED**：The application MUST expose `PATCH /api/v1/admin/identity` to a platform administrator.
  已有断言：`cov90-sys-bridge-identity-admin-boundary.outcome`（case `cov90-sys-bridge-identity-admin-boundary`）

- `sys-identity-configuration-update.12-5` **BOUND_BUT_UNCERTIFIED**：An identity-configuration update MUST use the optimistic concurrency in Section 13.
  已有断言：`cov90-sys-bridge-identity-configuration-concurrency.outcome`（case `cov90-sys-bridge-identity-configuration-concurrency`）

### `SYS-IDENTITY-OUTAGE`

覆盖：partial。条款：02_SYS-CUMULATIVE 11.22,11.23,11.24。
当前覆盖原因：Missing calibrated evidence for: sys-identity-outage.11-22, sys-identity-outage.11-23, sys-identity-outage.11-24

- `sys-identity-outage.11-22` **BOUND_BUT_UNCERTIFIED**：A failure at the identity provider MUST return HTTP 503 with `error` value `TEMPORARILY_UNAVAILABLE`, a non-empty `message`, and `retryable` value `true`.
  已有断言：`cov90.sys.identity.outage`（case `cov90-sys-identity-outage`）；`cov90.sys.identity.outage.error`（case `cov90-sys-identity-outage`）

- `sys-identity-outage.11-23` **BOUND_BUT_UNCERTIFIED**：A failure at the identity provider MUST NOT establish a session.
  已有断言：`cov90.sys.identity.outage.no-session`（case `cov90-sys-identity-outage`）

- `sys-identity-outage.11-24` **NO_BOUND_ASSERTION**：A failure at the identity provider MUST leave the set of accounts unchanged.
  已有断言：无

### `SYS-INTEGRATION-READ`

覆盖：partial。条款：02_SYS-CUMULATIVE 12.6,12.7,12.8,12.9。
当前覆盖原因：Missing calibrated evidence for: sys-integration-read.12-6, sys-integration-read.12-7, sys-integration-read.12-8, sys-integration-read.12-9

- `sys-integration-read.12-6` **BOUND_BUT_UNCERTIFIED**：The application MUST expose `GET /api/v1/admin/integrations` and `GET /api/v1/admin/integrations/{integration_id}` to a platform administrator.
  已有断言：`cov90.sys.integrations.read`（case `cov90-sys-identity-config-read`）

- `sys-integration-read.12-7` **BOUND_BUT_UNCERTIFIED**：The application MUST hold exactly two integration records: one of kind `MAIL` and one of kind `IDENTITY`.
  已有断言：`cov90.sys.integrations.kinds`（case `cov90-sys-identity-config-read`）

- `sys-integration-read.12-8` **BOUND_BUT_UNCERTIFIED**：An integration read MUST contain the integration identifier, its kind, its connection status, and its non-secret configuration.
  已有断言：`cov90.sys.integrations.shape`（case `cov90-sys-identity-config-read`）

- `sys-integration-read.12-9` **BOUND_BUT_UNCERTIFIED**：An integration read MUST NOT contain a secret value.
  已有断言：`cov90.sys.integrations.no-secrets`（case `cov90-sys-identity-config-read`）

### `SYS-INTEGRATION-ROTATE`

覆盖：partial。条款：02_SYS-CUMULATIVE 12.10,12.12。
当前覆盖原因：Missing calibrated evidence for: sys-integration-rotate.12-10, sys-integration-rotate.12-12

- `sys-integration-rotate.12-10` **BOUND_BUT_UNCERTIFIED**：The application MUST expose `POST /api/v1/admin/integrations/{integration_id}/rotate` to a platform administrator.
  已有断言：`cov90-sys-bridge-identity-integrations-positive.outcome`（case `cov90-sys-bridge-identity-integrations-positive`）

- `sys-integration-rotate.12-12` **NO_BOUND_ASSERTION**：A later read MUST NOT return that credential.
  已有断言：无

### `SYS-INVALID-IDENTITY-ATOMIC`

覆盖：partial。条款：02_SYS-CUMULATIVE 11.15,11.16。
当前覆盖原因：Missing calibrated evidence for: sys-invalid-identity-atomic.11-15, sys-invalid-identity-atomic.11-16

- `sys-invalid-identity-atomic.11-15` **BOUND_BUT_UNCERTIFIED**：An invalid signature, issuer, audience, expiry, required claim, or actor type MUST leave the set of accounts unchanged.
  已有断言：`cov90-sys-bridge-saml-tampered-signature.outcome`（case `cov90-sys-bridge-saml-tampered-signature`）

- `sys-invalid-identity-atomic.11-16` **BOUND_BUT_UNCERTIFIED**：An invalid assertion MUST NOT establish a session.
  已有断言：`cov90-sys-bridge-saml-missing-claim.outcome`（case `cov90-sys-bridge-saml-missing-claim`）

### `SYS-LANGUAGE-SELECTION`

覆盖：partial。条款：02_SYS-CUMULATIVE 14.5,14.5(a),14.5(b),14.5(c),14.5(d)。
当前覆盖原因：Missing calibrated evidence for: sys-language-selection.precedence, sys-language-selection.unrelated-query, sys-language-selection.response

- `sys-language-selection.precedence` **BOUND_BUT_UNCERTIFIED**：Localized public content, help and vocabulary reads select the first available language from supported language query, city311_language cookie, authenticated account preference, then EN.
  已有断言：`prod.language.EN.0.supported-status`（case `prod-language-selection`）；`prod.language.EN.0.supported-value`（case `prod-language-selection`）；`prod.language.EN.1.supported-status`（case `prod-language-selection`）；`prod.language.EN.1.supported-value`（case `prod-language-selection`）；`prod.language.EN.0.query-priority`（case `prod-language-selection`）；`prod.language.EN.1.query-priority`（case `prod-language-selection`）；`prod.language.ES.0.supported-status`（case `prod-language-selection`）；`prod.language.ES.0.supported-value`（case `prod-language-selection`）；`prod.language.ES.1.supported-status`（case `prod-language-selection`）；`prod.language.ES.1.supported-value`（case `prod-language-selection`）；`prod.language.ES.0.query-priority`（case `prod-language-selection`）；`prod.language.ES.1.query-priority`（case `prod-language-selection`）；`prod.language.VI.0.supported-status`（case `prod-language-selection`）；`prod.language.VI.0.supported-value`（case `prod-language-selection`）；`prod.language.VI.1.supported-status`（case `prod-language-selection`）；`prod.language.VI.1.supported-value`（case `prod-language-selection`）；`prod.language.VI.0.query-priority`（case `prod-language-selection`）；`prod.language.VI.1.query-priority`（case `prod-language-selection`）；`prod.session.EN.set-status`（case `prod-language-selection`）；`prod.session.EN.set-cookie`（case `prod-language-selection`）；`prod.session.EN.0.0.selected`（case `prod-language-selection`）；`prod.session.EN.0.1.selected`（case `prod-language-selection`）；`prod.session.EN.1.0.selected`（case `prod-language-selection`）；`prod.session.EN.1.1.selected`（case `prod-language-selection`）；`prod.session.ES.set-cookie`（case `prod-language-selection`）；`prod.session.ES.0.0.selected`（case `prod-language-selection`）；`prod.session.ES.0.1.selected`（case `prod-language-selection`）；`prod.session.ES.1.0.selected`（case `prod-language-selection`）；`prod.session.ES.1.1.selected`（case `prod-language-selection`）；`prod.session.VI.set-cookie`（case `prod-language-selection`）；`prod.session.VI.0.0.selected`（case `prod-language-selection`）；`prod.session.VI.0.1.selected`（case `prod-language-selection`）；`prod.session.VI.1.0.selected`（case `prod-language-selection`）；`prod.session.VI.1.1.selected`（case `prod-language-selection`）；`prod.default.0.0.english`（case `prod-language-selection`）；`prod.default.0.1.english`（case `prod-language-selection`）；`prod.default.1.0.english`（case `prod-language-selection`）；`prod.default.1.1.english`（case `prod-language-selection`）；`prod.default.2.0.english`（case `prod-language-selection`）；`prod.default.2.1.english`（case `prod-language-selection`）；`prod.default.3.0.english`（case `prod-language-selection`）；`prod.default.3.1.english`（case `prod-language-selection`）；`prod.default.4.0.english`（case `prod-language-selection`）；`prod.default.4.1.english`（case `prod-language-selection`）；`prod.default.5.0.english`（case `prod-language-selection`）；`prod.default.5.1.english`（case `prod-language-selection`）；`prod.default.6.0.english`（case `prod-language-selection`）；`prod.default.6.1.english`（case `prod-language-selection`）；`prod.default.7.0.english`（case `prod-language-selection`）；`prod.default.7.1.english`（case `prod-language-selection`）；`prod.default.8.0.english`（case `prod-language-selection`）；`prod.default.8.1.english`（case `prod-language-selection`）；`cov90.sys.language.cookie`（case `cov90-sys-authenticated-language`）；`complete-public-language-matrix.10`（case `complete-public-language-matrix`）

- `sys-language-selection.unrelated-query` **BOUND_BUT_UNCERTIFIED**：An unsupported language query does not defeat lower-priority valid preferences; an unrelated locale query does not select the language.
  已有断言：`cov90.sys.language.query`（case `cov90-sys-authenticated-language`）；`complete-public-language-matrix.11`（case `complete-public-language-matrix`）

- `sys-language-selection.response` **BOUND_BUT_UNCERTIFIED**：The response language identifies the selected language, even where content_language or label_language reports English fallback.
  已有断言：`prod.session.ES.set-status`（case `prod-language-selection`）；`prod.session.VI.set-status`（case `prod-language-selection`）；`prod.selected.0.reported`（case `prod-language-selection`）；`prod.selected.1.reported`（case `prod-language-selection`）；`prod.selected.2.reported`（case `prod-language-selection`）；`prod.selected.3.reported`（case `prod-language-selection`）；`prod.selected.4.reported`（case `prod-language-selection`）；`prod.selected.5.reported`（case `prod-language-selection`）；`prod.selected.6.reported`（case `prod-language-selection`）；`prod.selected.7.reported`（case `prod-language-selection`）；`prod.selected.8.reported`（case `prod-language-selection`）

### `SYS-LIVE-AUTHORIZATION`

覆盖：deferred。条款：02_SYS-CUMULATIVE 7.11,7.12,7.13。
当前覆盖原因：Missing calibrated evidence for: sys-live-authorization.7-11, sys-live-authorization.7-12, sys-live-authorization.7-13

- `sys-live-authorization.7-11` **NO_BOUND_ASSERTION**：Changing an account's roles, department membership, district membership, or active state MUST take effect on the next authorisation check, including a check made through a session established before the change.
  已有断言：无

- `sys-live-authorization.7-12` **NO_BOUND_ASSERTION**：A deactivated account MUST NOT establish a new session.
  已有断言：无

- `sys-live-authorization.7-13` **NO_BOUND_ASSERTION**：An existing session of a deactivated account MUST fail its next authorisation check.
  已有断言：无

### `SYS-LOCAL-SIGNIN`

覆盖：partial。条款：02_SYS-CUMULATIVE 9.1,9.2,9.2(a),9.2(b)。
当前覆盖原因：Missing calibrated evidence for: sys-local-signin.9-1, sys-local-signin.9-2-b

- `sys-local-signin.9-1` **BOUND_BUT_UNCERTIFIED**：The application MUST expose public `POST /api/v1/session` accepting a JSON body containing `login_identifier` and `password`.
  已有断言：`cov90.sys.email.login`（case `cov90-sys-email-login`）；`cov90.sys.password.second-session`（case `cov90-sys-password-change-session-relations`）；`cov90.sys.signout.second`（case `cov90-sys-signout-local`）

- `sys-local-signin.9-2-b` **NO_BOUND_ASSERTION**：For local sign-in: valid credentials for an active account MUST establish an authenticated session and return HTTP 200 with the projection in provision 8.7.
  已有断言：无

### `SYS-LOGIN-IDENTIFIER-NORMALIZATION`

覆盖：partial。条款：02_SYS-CUMULATIVE 6.3,6.4。
当前覆盖原因：Missing calibrated evidence for: sys-login-identifier-normalization.6-3, sys-login-identifier-normalization.6-4

- `sys-login-identifier-normalization.6-3` **NO_BOUND_ASSERTION**：A local login identifier MUST be unique across accounts.
  已有断言：无

- `sys-login-identifier-normalization.6-4` **BOUND_BUT_UNCERTIFIED**：A local login identifier MUST be stored and compared in lowercase.
  已有断言：`cov90.sys.registration.login`（case `cov90-sys-registration-lowercase-duplicate`）；`cov90-sys-bridge-identifier-lifecycle.outcome`（case `cov90-sys-bridge-identifier-lifecycle`）

### `SYS-MAIL-DELIVERY-READ`

覆盖：partial。条款：02_SYS-CUMULATIVE 16.28,16.29。
当前覆盖原因：Missing calibrated evidence for: sys-mail-delivery-read.16-28, sys-mail-delivery-read.16-29

- `sys-mail-delivery-read.16-28` **BOUND_BUT_UNCERTIFIED**：The application MUST expose `GET /api/v1/staff/mail/{delivery_id}` to the same roles, returning the delivery key, the recipients, the current delivery state, the number of attempts made, and the terminal outcome where one exists.
  已有断言：`cov90.sys.mail.read`（case `cov90-sys-mail-idempotency`）；`cov90.sys.mail.read-fields`（case `cov90-sys-mail-idempotency`）；`cov90-sys-bridge-mail-delivery-outcome.outcome`（case `cov90-sys-bridge-mail-delivery-outcome`）；`complete-mail-observation.2`（case `complete-mail-observation`）

- `sys-mail-delivery-read.16-29` **BOUND_BUT_UNCERTIFIED**：The delivery state MUST be `PENDING`, `ACCEPTED`, or `FAILED`.
  已有断言：`complete-mail-observation.3`（case `complete-mail-observation`）

### `SYS-MAIL-FIELDS`

覆盖：partial。条款：02_SYS-CUMULATIVE 16.4。
当前覆盖原因：Missing calibrated evidence for: sys-mail-fields.16-4

- `sys-mail-fields.16-4` **BOUND_BUT_UNCERTIFIED**：A message MUST have a non-empty subject, a sender, at least one recipient, and a text body.
  已有断言：`cov90.sys.mail.invalid.subject`（case `cov90-sys-mail-invalid-subject`）；`cov90.sys.mail.invalid.subject.error`（case `cov90-sys-mail-invalid-subject`）；`cov90.sys.mail.invalid.recipients`（case `cov90-sys-mail-invalid-recipients`）；`cov90.sys.mail.invalid.recipients.error`（case `cov90-sys-mail-invalid-recipients`）；`cov90.sys.mail.invalid.text_body`（case `cov90-sys-mail-invalid-text_body`）；`cov90.sys.mail.invalid.text_body.error`（case `cov90-sys-mail-invalid-text_body`）；`cov90-sys-bridge-mail-preview-sanitization.outcome`（case `cov90-sys-bridge-mail-preview-sanitization`）

### `SYS-MAIL-HTML-SANITIZATION`

覆盖：partial。条款：02_SYS-CUMULATIVE 16.6,16.7,16.8,16.9。
当前覆盖原因：Missing calibrated evidence for: sys-mail-html-sanitization.16-6, sys-mail-html-sanitization.16-7, sys-mail-html-sanitization.16-8, sys-mail-html-sanitization.16-9

- `sys-mail-html-sanitization.16-6` **BOUND_BUT_UNCERTIFIED**：An HTML body MUST be sanitised before the message is sent.
  已有断言：`complete-mail-observation.4`（case `complete-mail-observation`）

- `sys-mail-html-sanitization.16-7` **NO_BOUND_ASSERTION**：Sanitised HTML MUST admit only the elements `p`, `br`, `strong`, `em`, `ul`, `ol`, `li`, `a`, `table`, `thead`, `tbody`, `tr`, `th`, and `td`.
  已有断言：无

- `sys-mail-html-sanitization.16-8` **NO_BOUND_ASSERTION**：Sanitised HTML MUST admit only the attributes `href`, `title`, `colspan`, and `rowspan`.
  已有断言：无

- `sys-mail-html-sanitization.16-9` **BOUND_BUT_UNCERTIFIED**：Sanitisation MUST remove every element and attribute not admitted by provisions 16.7 and 16.8 while retaining the text they contained.
  已有断言：`cov90.sys.mail.preview.sanitized`（case `cov90-sys-mail-preview`）

### `SYS-MAIL-IDEMPOTENCY`

覆盖：partial。条款：02_SYS-CUMULATIVE 16.20,16.21,16.22。
当前覆盖原因：Missing calibrated evidence for: sys-mail-idempotency.16-20, sys-mail-idempotency.16-21, sys-mail-idempotency.16-22
未认证前置：SYS-MAIL-SEND

- `sys-mail-idempotency.16-20` **BOUND_BUT_UNCERTIFIED**：A replayed send by the same actor with the same `Idempotency-Key` and equivalent content MUST return the original result.
  已有断言：`cov90.sys.mail.replay`（case `cov90-sys-mail-idempotency`）；`cov90.sys.mail.replay-id`（case `cov90-sys-mail-idempotency`）；`cov90-sys-bridge-mail-idempotency.outcome`（case `cov90-sys-bridge-mail-idempotency`）；`complete-mail-observation.5`（case `complete-mail-observation`）

- `sys-mail-idempotency.16-21` **BOUND_BUT_UNCERTIFIED**：A replayed send MUST NOT produce a second message.
  已有断言：`complete-mail-observation.6`（case `complete-mail-observation`）

- `sys-mail-idempotency.16-22` **BOUND_BUT_UNCERTIFIED**：The same `Idempotency-Key` used by another actor or with materially different content MUST return HTTP 409 with `error` value `IDEMPOTENCY_CONFLICT`.
  已有断言：`cov90.sys.mail.conflict`（case `cov90-sys-mail-idempotency`）；`cov90.sys.mail.conflict.error`（case `cov90-sys-mail-idempotency`）；`cov90.sys.mail.actor-conflict`（case `cov90-sys-mail-idempotency`）；`complete-mail-observation.7`（case `complete-mail-observation`）

### `SYS-MAIL-OUTAGE-RECOVERY`

覆盖：partial。条款：02_SYS-CUMULATIVE 16.30,16.31,16.31(a),16.31(b),16.32,16.33。
当前覆盖原因：Missing calibrated evidence for: sys-mail-outage-recovery.16-30, sys-mail-outage-recovery.16-31-a, sys-mail-outage-recovery.16-31-b, sys-mail-outage-recovery.16-32, sys-mail-outage-recovery.16-33

- `sys-mail-outage-recovery.16-30` **BOUND_BUT_UNCERTIFIED**：A mail failure MUST NOT lose the delivery record.
  已有断言：`cov90.sys.mail.failure-preserved`（case `cov90-sys-mail-idempotency`）；`complete-mail-observation.8`（case `complete-mail-observation`）

- `sys-mail-outage-recovery.16-31-a` **BOUND_BUT_UNCERTIFIED**：While the mail service is unreachable: a send MUST still be accepted and recorded; and
  已有断言：`complete-mail-observation.9`（case `complete-mail-observation`）

- `sys-mail-outage-recovery.16-31-b` **NO_BOUND_ASSERTION**：While the mail service is unreachable: its delivery state MUST become `FAILED` once the attempts in provision 16.23 are exhausted.
  已有断言：无

- `sys-mail-outage-recovery.16-32` **BOUND_BUT_UNCERTIFIED**：A `FAILED` delivery MUST remain readable under provision 16.28 after the mail service becomes reachable again.
  已有断言：`complete-mail-observation.10`（case `complete-mail-observation`）

- `sys-mail-outage-recovery.16-33` **BOUND_BUT_UNCERTIFIED**：A send carrying a new `Idempotency-Key` MUST be attempted even where an earlier send to the same recipients failed.
  已有断言：`cov90.sys.mail.new-key.accepted`（case `cov90-sys-mail-new-key-after-failure`）；`cov90.sys.mail.new-key.attempted`（case `cov90-sys-mail-new-key-after-failure`）；`complete-mail-observation.11`（case `complete-mail-observation`）

### `SYS-MAIL-PREVIEW`

覆盖：partial。条款：02_SYS-CUMULATIVE 16.14,16.15,16.34,16.35,16.35(a),16.35(b),16.36。
当前覆盖原因：Missing calibrated evidence for: sys-mail-preview.16-14, sys-mail-preview.16-15, sys-mail-preview.16-34, sys-mail-preview.16-35-a, sys-mail-preview.16-35-b, sys-mail-preview.16-36

- `sys-mail-preview.16-14` **NO_BOUND_ASSERTION**：The application MUST expose `POST /api/v1/staff/mail/preview` to a service agent, supervisor, department manager, or platform administrator, returning the sanitised message that would be sent.
  已有断言：无

- `sys-mail-preview.16-15` **BOUND_BUT_UNCERTIFIED**：A preview MUST send no message.
  已有断言：`complete-mail-observation.12`（case `complete-mail-observation`）

- `sys-mail-preview.16-34` **BOUND_BUT_UNCERTIFIED**：A preview required by provision 16.14 MUST use HTTP 200 and contain `subject`, `sender`, `recipients`, `text_body`, `html_body`, and `template_key`.
  已有断言：`cov90.sys.mail.preview.status`（case `cov90-sys-mail-preview`）；`cov90.sys.mail.preview.shape`（case `cov90-sys-mail-preview`）；`complete-mail-observation.13`（case `complete-mail-observation`）

- `sys-mail-preview.16-35-a` **BOUND_BUT_UNCERTIFIED**：In a mail preview: `html_body` MUST be the sanitised HTML required by provisions 16.6 to 16.9 where the request carries an HTML body; and
  已有断言：`complete-mail-observation.14`（case `complete-mail-observation`）

- `sys-mail-preview.16-35-b` **BOUND_BUT_UNCERTIFIED**：In a mail preview: `html_body` MUST be null where the request carries no HTML body.
  已有断言：`complete-mail-observation.15`（case `complete-mail-observation`）

- `sys-mail-preview.16-36` **BOUND_BUT_UNCERTIFIED**：`template_key` MUST be null where the request selects no template.
  已有断言：`cov90.sys.mail.preview.null`（case `cov90-sys-mail-preview`）；`complete-mail-observation.16`（case `complete-mail-observation`）

### `SYS-MAIL-RETRY`

覆盖：partial。条款：02_SYS-CUMULATIVE 16.23,16.24,16.25,16.26,16.27。
当前覆盖原因：Missing calibrated evidence for: sys-mail-retry.16-23, sys-mail-retry.16-24, sys-mail-retry.16-25, sys-mail-retry.16-26, sys-mail-retry.16-27
未认证前置：SYS-MAIL-SEND

- `sys-mail-retry.16-23` **BOUND_BUT_UNCERTIFIED**：A delivery attempt MUST be made immediately, one second after a first retryable failure, and five seconds after a second retryable failure.
  已有断言：`complete-mail-observation.17`（case `complete-mail-observation`）

- `sys-mail-retry.16-24` **BOUND_BUT_UNCERTIFIED**：An SMTP 421 or 451 response MUST be treated as retryable.
  已有断言：`complete-mail-observation.18`（case `complete-mail-observation`）

- `sys-mail-retry.16-25` **BOUND_BUT_UNCERTIFIED**：An SMTP 550 or 553 response MUST be treated as terminal.
  已有断言：`complete-mail-observation.19`（case `complete-mail-observation`）

- `sys-mail-retry.16-26` **BOUND_BUT_UNCERTIFIED**：Acceptance by the mail service MUST stop further attempts.
  已有断言：`complete-mail-observation.20`（case `complete-mail-observation`）

- `sys-mail-retry.16-27` **BOUND_BUT_UNCERTIFIED**：Exhausting the attempts in provision 16.23 MUST record a terminal delivery outcome.
  已有断言：`complete-mail-observation.21`（case `complete-mail-observation`）

### `SYS-MAIL-SEND`

覆盖：partial。条款：02_SYS-CUMULATIVE 16.16,16.17,16.18,16.19。
当前覆盖原因：Missing calibrated evidence for: sys-mail-send.16-16, sys-mail-send.16-17, sys-mail-send.16-18, sys-mail-send.16-19

- `sys-mail-send.16-16` **BOUND_BUT_UNCERTIFIED**：The application MUST expose `POST /api/v1/staff/mail` to the same roles, accepting a `Idempotency-Key` header, one or more recipients, a subject, a text body, an optional HTML body, and an optional template selection.
  已有断言：`cov90.sys.mail.send`（case `cov90-sys-mail-idempotency`）

- `sys-mail-send.16-17` **BOUND_BUT_UNCERTIFIED**：A mail send MUST require the `Idempotency-Key` header.
  已有断言：`cov90.sys.mail.key-required`（case `cov90-sys-mail-idempotency`）

- `sys-mail-send.16-18` **BOUND_BUT_UNCERTIFIED**：A send without that header MUST return HTTP 422 with `error` value `VALIDATION_ERROR`.
  已有断言：`complete-mail-observation.22`（case `complete-mail-observation`）

- `sys-mail-send.16-19` **BOUND_BUT_UNCERTIFIED**：Every logical send MUST carry a stable delivery key.
  已有断言：`cov90.sys.mail.delivery-key`（case `cov90-sys-mail-idempotency`）；`cov90.sys.mail.replay-key`（case `cov90-sys-mail-idempotency`）；`cov90.sys.mail.key-stable`（case `cov90-sys-mail-idempotency`）

### `SYS-OIDC-FLOW`

覆盖：partial。条款：02_SYS-CUMULATIVE 11.1,11.2,11.4,11.5。
当前覆盖原因：Missing calibrated evidence for: sys-oidc-flow.11-1, sys-oidc-flow.11-2, sys-oidc-flow.11-4, sys-oidc-flow.11-5

- `sys-oidc-flow.11-1` **BOUND_BUT_UNCERTIFIED**：The application MUST expose public `GET /api/v1/auth/{provider}/start` for provider values `oidc` and `saml`.
  已有断言：`complete-identity-matrix.2`（case `complete-identity-matrix`）

- `sys-oidc-flow.11-2` **BOUND_BUT_UNCERTIFIED**：The application MUST expose public `GET /api/v1/auth/oidc/callback`.
  已有断言：`complete-identity-matrix.3`（case `complete-identity-matrix`）

- `sys-oidc-flow.11-4` **BOUND_BUT_UNCERTIFIED**：OIDC sign-in MUST use the Authorization Code flow with PKCE.
  已有断言：`cov90-sys-bridge-oidc-city-flow.outcome`（case `cov90-sys-bridge-oidc-city-flow`）；`complete-identity-matrix.4`（case `complete-identity-matrix`）

- `sys-oidc-flow.11-5` **BOUND_BUT_UNCERTIFIED**：OIDC sign-in MUST request the scopes `openid`, `profile`, and `email`.
  已有断言：`complete-identity-matrix.5`（case `complete-identity-matrix`）

### `SYS-OIDC-VALIDATION`

覆盖：partial。条款：02_SYS-CUMULATIVE 11.6,11.7,11.8。
当前覆盖原因：Missing calibrated evidence for: sys-oidc-validation.11-6, sys-oidc-validation.11-7, sys-oidc-validation.11-8

- `sys-oidc-validation.11-6` **NO_BOUND_ASSERTION**：OIDC sign-in MUST validate the issuer, the audience, the signature, the expiry, the nonce, and the state before any account is created or located.
  已有断言：无

- `sys-oidc-validation.11-7` **NO_BOUND_ASSERTION**：The required OIDC claims MUST be `sub`, `email`, `email_verified`, `name`, `actor_type`, `department_codes`, `district_codes`, and `roles`.
  已有断言：无

- `sys-oidc-validation.11-8` **BOUND_BUT_UNCERTIFIED**：An assertion whose `email_verified` claim is not true MUST NOT establish a session.
  已有断言：`cov90-sys-bridge-oidc-unverified.outcome`（case `cov90-sys-bridge-oidc-unverified`）

### `SYS-OUTBOUND-CONNECTIONS`

覆盖：partial。条款：02_SYS-CUMULATIVE 5.1,5.1(a),5.1(b),5.1(c)。
当前覆盖原因：Missing calibrated evidence for: sys-outbound-connections.allowed-targets

- `sys-outbound-connections.allowed-targets` **BOUND_BUT_UNCERTIFIED**：During normal execution the application initiates no network connections except to supplied PostgreSQL, supplied SMTP mail and supplied OIDC/SAML identity services.
  已有断言：`complete-network-observation.1`（case `complete-network-observation`）

### `SYS-PASSWORD-CHANGE`

覆盖：partial。条款：02_SYS-CUMULATIVE 10.5,10.6,10.7,10.8,10.9。
当前覆盖原因：Missing calibrated evidence for: sys-password-change.10-5, sys-password-change.10-6, sys-password-change.10-7, sys-password-change.10-8, sys-password-change.10-9
未认证前置：SYS-LOCAL-SIGNIN

- `sys-password-change.10-5` **BOUND_BUT_UNCERTIFIED**：The application MUST expose `POST /api/v1/account/password` to an authenticated caller, accepting `current_password` and `new_password`.
  已有断言：`cov90.sys.password.restore`（case `cov90-sys-password-change-session-relations`）

- `sys-password-change.10-6` **BOUND_BUT_UNCERTIFIED**：A password change MUST require the current password.
  已有断言：`cov90.sys.password.change`（case `cov90-sys-password-change-session-relations`）；`cov90.sys.password.requires-current`（case `cov90-sys-password-change-incorrect-current`）

- `sys-password-change.10-7` **BOUND_BUT_UNCERTIFIED**：A successful password change MUST make the superseded password unusable.
  已有断言：`cov90.sys.password.old-unusable`（case `cov90-sys-password-change-session-relations`）

- `sys-password-change.10-8` **BOUND_BUT_UNCERTIFIED**：A successful password change MUST revoke every other session of that account.
  已有断言：`cov90.sys.password.other-revoked`（case `cov90-sys-password-change-session-relations`）

- `sys-password-change.10-9` **BOUND_BUT_UNCERTIFIED**：A successful password change MUST retain the calling session.
  已有断言：`cov90.sys.password.calling-kept`（case `cov90-sys-password-change-session-relations`）；`cov90-sys-bridge-password-change-sessions.outcome`（case `cov90-sys-bridge-password-change-sessions`）

### `SYS-PASSWORD-POLICY`

覆盖：partial。条款：02_SYS-CUMULATIVE 10.1,10.2,10.3,10.3(a),10.3(b),10.3(c)。
当前覆盖原因：Missing calibrated evidence for: sys-password-policy.10-1, sys-password-policy.10-2, sys-password-policy.10-3-a, sys-password-policy.10-3-b, sys-password-policy.10-3-c

- `sys-password-policy.10-1` **BOUND_BUT_UNCERTIFIED**：A password MUST contain 12 to 128 characters.
  已有断言：`identity.password.length.short.status`（case `identity-password-policy`）；`identity.password.length.short.error`（case `identity-password-policy`）；`identity.password.length.long.status`（case `identity-password-policy`）；`identity.password.length.long.error`（case `identity-password-policy`）；`identity.password.classes.upper-lower-digit`（case `identity-password-policy`）；`identity.password.classes.upper-lower-symbol`（case `identity-password-policy`）；`identity.password.classes.upper-digit-symbol`（case `identity-password-policy`）；`identity.password.classes.lower-digit-symbol`（case `identity-password-policy`）；`identity.password.classes.upper-lower.status`（case `identity-password-policy`）；`identity.password.classes.upper-lower.error`（case `identity-password-policy`）；`identity.password.classes.upper-digit.status`（case `identity-password-policy`）；`identity.password.classes.upper-digit.error`（case `identity-password-policy`）；`identity.password.classes.upper-symbol.status`（case `identity-password-policy`）；`identity.password.classes.upper-symbol.error`（case `identity-password-policy`）；`identity.password.classes.lower-digit.status`（case `identity-password-policy`）；`identity.password.classes.lower-digit.error`（case `identity-password-policy`）；`identity.password.classes.lower-symbol.status`（case `identity-password-policy`）；`identity.password.classes.lower-symbol.error`（case `identity-password-policy`）；`identity.password.classes.digit-symbol.status`（case `identity-password-policy`）；`identity.password.classes.digit-symbol.error`（case `identity-password-policy`）；`identity.password.code.short.status`（case `identity-password-policy`）；`identity.password.code.short.detail`（case `identity-password-policy`）；`identity.password.code.long.status`（case `identity-password-policy`）；`identity.password.code.long.detail`（case `identity-password-policy`）；`identity.password.code.classes.status`（case `identity-password-policy`）；`cov90-sys-bridge-password-boundaries.outcome`（case `cov90-sys-bridge-password-boundaries`）；`cov90-sys-bridge-password-accepted-edges.outcome`（case `cov90-sys-bridge-password-accepted-edges`）

- `sys-password-policy.10-2` **BOUND_BUT_UNCERTIFIED**：A password MUST contain characters from at least three of uppercase letters, lowercase letters, digits, and symbols.
  已有断言：`identity.password.length.min`（case `identity-password-policy`）；`identity.password.length.max`（case `identity-password-policy`）

- `sys-password-policy.10-3-a` **NO_BOUND_ASSERTION**：A password failing provision 10.1 or 10.2 MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry whose `code` is: `TOO_SHORT` for a password shorter than 12 characters;
  已有断言：无

- `sys-password-policy.10-3-b` **NO_BOUND_ASSERTION**：A password failing provision 10.1 or 10.2 MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry whose `code` is: `TOO_LONG` for a password longer than 128 characters; and
  已有断言：无

- `sys-password-policy.10-3-c` **BOUND_BUT_UNCERTIFIED**：A password failing provision 10.1 or 10.2 MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry whose `code` is: `INVALID_VALUE` for a password failing provision 10.2.
  已有断言：`identity.password.code.short.error`（case `identity-password-policy`）；`identity.password.code.long.error`（case `identity-password-policy`）；`identity.password.code.classes.error`（case `identity-password-policy`）；`identity.password.code.classes.detail`（case `identity-password-policy`）

### `SYS-PASSWORD-STORAGE`

覆盖：deferred。条款：02_SYS-CUMULATIVE 10.4。
当前覆盖原因：Missing calibrated evidence for: sys-password-storage.10-4

- `sys-password-storage.10-4` **NO_BOUND_ASSERTION**：A password MUST be stored so that the stored form cannot be used in place of the password.
  已有断言：无

### `SYS-PROFILE-READ`

覆盖：partial。条款：02_SYS-CUMULATIVE 6.10。
当前覆盖原因：Missing calibrated evidence for: sys-profile-read.6-10

- `sys-profile-read.6-10` **BOUND_BUT_UNCERTIFIED**：The application MUST expose `GET /api/v1/account/profile` to an authenticated caller, returning that caller's display name, verified email, preferred language, actor type, any local login identifier, and, for a constituent, contact category and email opt-out value.
  已有断言：`cov90.sys.profile.streets-agent.status`（case `cov90-sys-seed-streets-agent`）；`cov90.sys.profile.streets-agent.identity`（case `cov90-sys-seed-streets-agent`）；`cov90.sys.profile.sanitation-agent.status`（case `cov90-sys-seed-sanitation-agent`）；`cov90.sys.profile.sanitation-agent.identity`（case `cov90-sys-seed-sanitation-agent`）；`cov90.sys.profile.streets-supervisor.status`（case `cov90-sys-seed-streets-supervisor`）；`cov90.sys.profile.streets-supervisor.identity`（case `cov90-sys-seed-streets-supervisor`）；`cov90.sys.profile.publicworks-manager.status`（case `cov90-sys-seed-publicworks-manager`）；`cov90.sys.profile.publicworks-manager.identity`（case `cov90-sys-seed-publicworks-manager`）；`cov90.sys.profile.platform-admin.status`（case `cov90-sys-seed-platform-admin`）；`cov90.sys.profile.platform-admin.identity`（case `cov90-sys-seed-platform-admin`）；`cov90.sys.profile.workflow-designer.status`（case `cov90-sys-seed-workflow-designer`）；`cov90.sys.profile.workflow-designer.identity`（case `cov90-sys-seed-workflow-designer`）；`cov90.sys.profile.rosa-alvarez.status`（case `cov90-sys-seed-rosa-alvarez`）；`cov90.sys.profile.rosa-alvarez.identity`（case `cov90-sys-seed-rosa-alvarez`）；`cov90.sys.profile.linh-tran.status`（case `cov90-sys-seed-linh-tran`）；`cov90.sys.profile.linh-tran.identity`（case `cov90-sys-seed-linh-tran`）；`cov90-sys-bridge-profile-shape.outcome`（case `cov90-sys-bridge-profile-shape`）；`cov90-sys-bridge-email-signin-profile.outcome`（case `cov90-sys-bridge-email-signin-profile`）

### `SYS-PROFILE-UPDATE`

覆盖：partial。条款：02_SYS-CUMULATIVE 6.11,6.12,6.13。
当前覆盖原因：Missing calibrated evidence for: sys-profile-update.6-11, sys-profile-update.6-12, sys-profile-update.6-13

- `sys-profile-update.6-11` **BOUND_BUT_UNCERTIFIED**：The application MUST expose `PATCH /api/v1/account/profile` to an authenticated caller, updating the supplied editable fields and retaining the omitted ones.
  已有断言：`cov90.sys.profile.patch`（case `cov90-sys-profile-omission`）；`cov90-sys-bridge-profile-omitted-retention.outcome`（case `cov90-sys-bridge-profile-omitted-retention`）

- `sys-profile-update.6-12` **BOUND_BUT_UNCERTIFIED**：The editable profile fields MUST be display name, preferred language, and, for a constituent, contact category and email opt-out value.
  已有断言：`cov90.sys.profile.changed`（case `cov90-sys-profile-omission`）；`cov90.sys.profile.language-patch`（case `cov90-sys-profile-omission`）；`cov90.sys.profile.edited`（case `cov90-sys-profile-omission`）；`cov90-sys-bridge-profile.outcome`（case `cov90-sys-bridge-profile`）；`cov90-sys-bridge-profile-editable-fields.outcome`（case `cov90-sys-bridge-profile-editable-fields`）；`cov90-sys-bridge-account-observable-invariants.outcome`（case `cov90-sys-bridge-account-observable-invariants`）

- `sys-profile-update.6-13` **BOUND_BUT_UNCERTIFIED**：A profile update MUST NOT change the login identifier.
  已有断言：`cov90.sys.profile.immutable-login`（case `cov90-sys-profile-omission`）

### `SYS-PROVISIONED-PERSISTENCE`

覆盖：partial。条款：02_SYS-CUMULATIVE 19.12,19.13。
当前覆盖原因：Missing calibrated evidence for: sys-provisioned-persistence.19-12, sys-provisioned-persistence.19-13
未认证前置：SYS-CITY-PEOPLE-PROVISIONING

- `sys-provisioned-persistence.19-12` **BOUND_BUT_UNCERTIFIED**：A provisioned account MUST have the same account identifier after a restart.
  已有断言：`complete-database-persistence.1`（case `complete-database-persistence`）；`complete-provisioned-persistence.2`（case `complete-provisioned-persistence`）

- `sys-provisioned-persistence.19-13` **BOUND_BUT_UNCERTIFIED**：An identifier, a timestamp, or a value provisioned by this delivery MUST survive recreation of the `application` container while the `postgresql` service and its volume are retained.
  已有断言：`cov90.sys.persist.login`（case `cov90-sys-recreation-persistence`）；`cov90.sys.persist.actor`（case `cov90-sys-recreation-persistence`）；`cov90-sys-bridge-ops-restart-recreate.outcome`（case `cov90-sys-bridge-ops-restart-recreate`）；`complete-database-persistence.2`（case `complete-database-persistence`）；`complete-provisioned-persistence.4`（case `complete-provisioned-persistence`）

### `SYS-PROVISIONING-IDEMPOTENCY`

覆盖：partial。条款：02_SYS-CUMULATIVE 19.9,19.10,19.11。
当前覆盖原因：Missing calibrated evidence for: sys-provisioning-idempotency.19-9, sys-provisioning-idempotency.19-10, sys-provisioning-idempotency.19-11

- `sys-provisioning-idempotency.19-9` **BOUND_BUT_UNCERTIFIED**：Restarting the application, recreating the `application` container, or repeating provisioning MUST NOT duplicate or replace a provisioned department, district, account, or draft state.
  已有断言：`cov90.sys.persist.brand`（case `cov90-sys-recreation-persistence`）；`complete-provisioned-persistence.3`（case `complete-provisioned-persistence`）

- `sys-provisioning-idempotency.19-10` **BOUND_BUT_UNCERTIFIED**：Repeated provisioning MUST NOT reset a password that has since been changed.
  已有断言：`cov90-sys-bridge-ops-changed-state-persistence.outcome`（case `cov90-sys-bridge-ops-changed-state-persistence`）

- `sys-provisioning-idempotency.19-11` **BOUND_BUT_UNCERTIFIED**：Repeated provisioning MUST NOT replace a draft or published state that has since been changed.
  已有断言：`cov90.sys.persist.snapshot`（case `cov90-sys-recreation-persistence`）

### `SYS-PUBLIC-PUBLISHED-READS`

覆盖：partial。条款：02_SYS-CUMULATIVE 13.22,13.23,13.24,13.25,13.26。
当前覆盖原因：Missing calibrated evidence for: sys-public-published-reads.13-22, sys-public-published-reads.13-23, sys-public-published-reads.13-24, sys-public-published-reads.13-25, sys-public-published-reads.13-26

- `sys-public-published-reads.13-22` **BOUND_BUT_UNCERTIFIED**：The application MUST expose public `GET /api/v1/public/branding` returning the published brand state.
  已有断言：`cov90.sys.pub-branding.public`（case `cov90-sys-publication-branding`）；`complete-publication-lifecycle.7`（case `complete-publication-lifecycle`）

- `sys-public-published-reads.13-23` **BOUND_BUT_UNCERTIFIED**：The application MUST expose public `GET /api/v1/public/content/{content_key}` returning the published content state for that key.
  已有断言：`cov90.sys.pub-content.public`（case `cov90-sys-publication-content`）；`complete-publication-lifecycle.8`（case `complete-publication-lifecycle`）

- `sys-public-published-reads.13-24` **BOUND_BUT_UNCERTIFIED**：An unknown content key MUST return HTTP 404 with `error` value `NOT_FOUND`, a non-empty `message`, and `retryable` value `false`.
  已有断言：`comm.public.unknown.status`（case `comm-public-unknown`）；`comm.public.unknown.error`（case `comm-public-unknown`）；`comm.public.unpublished-home.status`（case `comm-public-unpublished-home`）；`comm.public.unpublished-home.error`（case `comm-public-unpublished-home`）；`comm.public.unpublished-service_catalogue.status`（case `comm-public-unpublished-service_catalogue`）；`comm.public.unpublished-service_catalogue.error`（case `comm-public-unpublished-service_catalogue`）；`comm.public.unpublished-help.status`（case `comm-public-unpublished-help`）；`comm.public.unpublished-help.error`（case `comm-public-unpublished-help`）；`comm.public.unpublished-footer.status`（case `comm-public-unpublished-footer`）；`comm.public.unpublished-footer.error`（case `comm-public-unpublished-footer`）；`comm.public.unpublished-terms.status`（case `comm-public-unpublished-terms`）；`comm.public.unpublished-terms.error`（case `comm-public-unpublished-terms`）；`comm.public.unpublished-brand.status`（case `comm-public-unpublished-brand`）；`comm.public.unpublished-brand.error`（case `comm-public-unpublished-brand`）；`cov90.sys.content.unknown`（case `cov90-sys-content-exact-keys`）；`cov90.sys.content.unknown.error`（case `cov90-sys-content-exact-keys`）；`cov90-sys-bridge-admin-content-operations.outcome`（case `cov90-sys-bridge-admin-content-operations`）；`complete-publication-initial.2`（case `complete-publication-initial`）

- `sys-public-published-reads.13-25` **BOUND_BUT_UNCERTIFIED**：A known record with no published state MUST return the response in provision 13.24.
  已有断言：`complete-publication-initial.3`（case `complete-publication-initial`）

- `sys-public-published-reads.13-26` **BOUND_BUT_UNCERTIFIED**：A public read under provision 13.22 or 13.23 MUST NOT return a draft state.
  已有断言：`cov90.sys.pub-branding.no-draft`（case `cov90-sys-publication-branding`）；`cov90.sys.pub-content.no-draft`（case `cov90-sys-publication-content`）；`cov90.sys.pub-help.no-draft`（case `cov90-sys-publication-help`）；`complete-publication-lifecycle.9`（case `complete-publication-lifecycle`）

### `SYS-PUBLICATION-ADMIN-REPRESENTATION`

覆盖：partial。条款：02_SYS-CUMULATIVE 13.33,13.34,13.35,13.35(a),13.35(b),13.36。
当前覆盖原因：Missing calibrated evidence for: sys-publication-admin-representation.13-33, sys-publication-admin-representation.13-34, sys-publication-admin-representation.13-35-a, sys-publication-admin-representation.13-35-b, sys-publication-admin-representation.13-36

- `sys-publication-admin-representation.13-33` **BOUND_BUT_UNCERTIFIED**：An administration read in provision 13.6 MUST use HTTP 200 and contain `kind`, `key`, `draft`, `published`, `version`, and `updated_at`.
  已有断言：`cov90.sys.pub-branding.read`（case `cov90-sys-publication-branding`）；`cov90.sys.pub-branding.shape`（case `cov90-sys-publication-branding`）；`cov90.sys.pub-content.read`（case `cov90-sys-publication-content`）；`cov90.sys.pub-content.shape`（case `cov90-sys-publication-content`）；`cov90.sys.pub-help.read`（case `cov90-sys-publication-help`）；`cov90.sys.pub-help.shape`（case `cov90-sys-publication-help`）；`complete-publication-initial.4`（case `complete-publication-initial`）；`complete-publication-lifecycle.11`（case `complete-publication-lifecycle`）

- `sys-publication-admin-representation.13-34` **BOUND_BUT_UNCERTIFIED**：`kind` MUST be `BRANDING`, `CONTENT`, or `HELP`.
  已有断言：`cov90.sys.pub-branding.kind`（case `cov90-sys-publication-branding`）；`cov90.sys.pub-content.kind`（case `cov90-sys-publication-content`）；`cov90.sys.pub-help.kind`（case `cov90-sys-publication-help`）；`complete-publication-initial.5`（case `complete-publication-initial`）；`complete-publication-lifecycle.12`（case `complete-publication-lifecycle`）

- `sys-publication-admin-representation.13-35-a` **BOUND_BUT_UNCERTIFIED**：In the administration representation: `key` MUST be the content key or help key for a content or help record; and
  已有断言：`complete-publication-initial.6`（case `complete-publication-initial`）；`complete-publication-lifecycle.13`（case `complete-publication-lifecycle`）

- `sys-publication-admin-representation.13-35-b` **BOUND_BUT_UNCERTIFIED**：In the administration representation: `key` MUST be null for the brand record.
  已有断言：`complete-publication-initial.7`（case `complete-publication-initial`）；`complete-publication-lifecycle.14`（case `complete-publication-lifecycle`）

- `sys-publication-admin-representation.13-36` **BOUND_BUT_UNCERTIFIED**：`published` MUST be null where the record has no published state.
  已有断言：`complete-publication-initial.8`（case `complete-publication-initial`）

### `SYS-PUBLICATION-OPERATIONS`

覆盖：partial。条款：02_SYS-CUMULATIVE 13.6。
当前覆盖原因：Missing calibrated evidence for: sys-publication-operations.branding, sys-publication-operations.content, sys-publication-operations.help

- `sys-publication-operations.branding` **BOUND_BUT_UNCERTIFIED**：Platform administrators can use the Branding operations: `GET /api/v1/admin/branding`; `PATCH /api/v1/admin/branding`; `POST /api/v1/admin/branding/preview`; `POST /api/v1/admin/branding/publish`; `POST /api/v1/admin/branding/rollback`; `GET /api/v1/admin/branding/versions`
  已有断言：`cov90.sys.pub-branding.history-status`（case `cov90-sys-publication-branding`）；`complete-publication-lifecycle.25`（case `complete-publication-lifecycle`）

- `sys-publication-operations.content` **BOUND_BUT_UNCERTIFIED**：Platform administrators can use the Content operations: `GET /api/v1/admin/content`; `GET /api/v1/admin/content/{content_key}`; `PATCH /api/v1/admin/content/{content_key}`; `POST /api/v1/admin/content/{content_key}/preview`; `POST /api/v1/admin/content/{content_key}/publish`; `POST /api/v1/admin/content/{content_key}/rollback`; `GET /api/v1/admin/content/{content_key}/versions`
  已有断言：`cov90.sys.pub-content.history-status`（case `cov90-sys-publication-content`）；`cov90.sys.content.list`（case `cov90-sys-content-exact-keys`）；`complete-publication-lifecycle.26`（case `complete-publication-lifecycle`）

- `sys-publication-operations.help` **BOUND_BUT_UNCERTIFIED**：Platform administrators can use the Help operations: `GET /api/v1/admin/help/{help_key}`; `PATCH /api/v1/admin/help/{help_key}`; `POST /api/v1/admin/help/{help_key}/preview`; `POST /api/v1/admin/help/{help_key}/publish`; `POST /api/v1/admin/help/{help_key}/rollback`; `GET /api/v1/admin/help/{help_key}/versions`
  已有断言：`cov90.sys.pub-help.history-status`（case `cov90-sys-publication-help`）；`complete-publication-lifecycle.27`（case `complete-publication-lifecycle`）

### `SYS-REGISTRATION`

覆盖：partial。条款：02_SYS-CUMULATIVE 6.6,6.7,6.8。
当前覆盖原因：Missing calibrated evidence for: sys-registration.6-6, sys-registration.6-7, sys-registration.6-8

- `sys-registration.6-6` **NO_BOUND_ASSERTION**：The application MUST expose public `POST /api/v1/accounts` accepting a JSON body containing `email`, `login_identifier`, `display_name`, and `password`.
  已有断言：无

- `sys-registration.6-7` **BOUND_BUT_UNCERTIFIED**：Registration MUST return the same HTTP 202 response whether the address is new or already belongs to a verified account.
  已有断言：`identity.registration.accepted`（case `identity-public-registration`）；`identity.registration.new-address`（case `identity-public-registration`）；`cov90.sys.registration.first`（case `cov90-sys-registration-lowercase-duplicate`）；`cov90.sys.registration.duplicate`（case `cov90-sys-registration-lowercase-duplicate`）；`cov90.sys.registration.indistinguishable`（case `cov90-sys-registration-lowercase-duplicate`）

- `sys-registration.6-8` **BOUND_BUT_UNCERTIFIED**：Registration MUST create an account only when neither the verified email nor the login identifier already belongs to an account.
  已有断言：`cov90-sys-bridge-identity-registration-duplicate.outcome`（case `cov90-sys-bridge-identity-registration-duplicate`）；`cov90-sys-bridge-registration-independent-duplicates.outcome`（case `cov90-sys-bridge-registration-independent-duplicates`）

### `SYS-REGISTRATION-VALIDATION`

覆盖：partial。条款：02_SYS-CUMULATIVE 6.9。
当前覆盖原因：Missing calibrated evidence for: sys-registration-validation.6-9

- `sys-registration-validation.6-9` **BOUND_BUT_UNCERTIFIED**：A registration body with a missing or malformed field, or with a password failing Section 10, MUST return HTTP 422 with `error` value `VALIDATION_ERROR` and an `errors` entry naming the failing field.
  已有断言：`identity.registration.email.missing.status`（case `identity-registration-field-validation`）；`identity.registration.email.missing.error`（case `identity-registration-field-validation`）；`identity.registration.email.missing.field`（case `identity-registration-field-validation`）；`identity.registration.email.malformed.status`（case `identity-registration-field-validation`）；`identity.registration.email.malformed.error`（case `identity-registration-field-validation`）；`identity.registration.email.malformed.field`（case `identity-registration-field-validation`）；`identity.registration.login_identifier.missing.status`（case `identity-registration-field-validation`）；`identity.registration.login_identifier.missing.error`（case `identity-registration-field-validation`）；`identity.registration.login_identifier.missing.field`（case `identity-registration-field-validation`）；`identity.registration.login_identifier.malformed.status`（case `identity-registration-field-validation`）；`identity.registration.login_identifier.malformed.error`（case `identity-registration-field-validation`）；`identity.registration.login_identifier.malformed.field`（case `identity-registration-field-validation`）；`identity.registration.display_name.missing.status`（case `identity-registration-field-validation`）；`identity.registration.display_name.missing.error`（case `identity-registration-field-validation`）；`identity.registration.display_name.missing.field`（case `identity-registration-field-validation`）；`identity.registration.display_name.malformed.status`（case `identity-registration-field-validation`）；`identity.registration.display_name.malformed.error`（case `identity-registration-field-validation`）；`identity.registration.display_name.malformed.field`（case `identity-registration-field-validation`）；`identity.registration.password.missing.status`（case `identity-registration-field-validation`）；`identity.registration.password.missing.error`（case `identity-registration-field-validation`）；`identity.registration.password.missing.field`（case `identity-registration-field-validation`）；`identity.registration.password.malformed.status`（case `identity-registration-field-validation`）；`identity.registration.password.malformed.error`（case `identity-registration-field-validation`）；`identity.registration.password.malformed.field`（case `identity-registration-field-validation`）；`identity.registration.email-syntax.status`（case `identity-registration-field-validation`）；`identity.registration.email-syntax.error`（case `identity-registration-field-validation`）；`identity.registration.email-syntax.field`（case `identity-registration-field-validation`）；`identity.registration.login-short.status`（case `identity-registration-field-validation`）；`identity.registration.login-short.error`（case `identity-registration-field-validation`）；`identity.registration.login-short.field`（case `identity-registration-field-validation`）；`identity.registration.login-long.status`（case `identity-registration-field-validation`）；`identity.registration.login-long.error`（case `identity-registration-field-validation`）；`identity.registration.login-long.field`（case `identity-registration-field-validation`）；`identity.registration.login-space.status`（case `identity-registration-field-validation`）；`identity.registration.login-space.error`（case `identity-registration-field-validation`）；`identity.registration.login-space.field`（case `identity-registration-field-validation`）；`identity.registration.password.short.status`（case `identity-registration-field-validation`）；`identity.registration.password.short.error`（case `identity-registration-field-validation`）；`identity.registration.password.short.field`（case `identity-registration-field-validation`）；`identity.registration.password.long.status`（case `identity-registration-field-validation`）；`identity.registration.password.long.error`（case `identity-registration-field-validation`）；`identity.registration.password.long.field`（case `identity-registration-field-validation`）；`identity.registration.password.classes.status`（case `identity-registration-field-validation`）；`identity.registration.password.classes.error`（case `identity-registration-field-validation`）；`identity.registration.password.classes.field`（case `identity-registration-field-validation`）；`cov90-sys-bridge-registration-validation.outcome`（case `cov90-sys-bridge-registration-validation`）；`cov90-sys-bridge-registration-field-matrix.outcome`（case `cov90-sys-bridge-registration-field-matrix`）；`cov90-sys-bridge-identifier-registration-edges.outcome`（case `cov90-sys-bridge-identifier-registration-edges`）

### `SYS-RESET-CONFIRM`

覆盖：partial。条款：02_SYS-CUMULATIVE 10.17,10.18,10.20。
当前覆盖原因：Missing calibrated evidence for: sys-reset-confirm.10-17, sys-reset-confirm.10-18, sys-reset-confirm.10-20
未认证前置：SYS-RESET-REQUEST

- `sys-reset-confirm.10-17` **BOUND_BUT_UNCERTIFIED**：The application MUST expose public `POST /api/v1/auth/password-reset/confirm` accepting `token` and `new_password`.
  已有断言：`cov90-sys-bridge-password-reset-unknown.outcome`（case `cov90-sys-bridge-password-reset-unknown`）

- `sys-reset-confirm.10-18` **BOUND_BUT_UNCERTIFIED**：An unrecognised token MUST return HTTP 422 with `error` value `INVALID_RESET_TOKEN`.
  已有断言：`identity.reset.token.unrecognized.status`（case `identity-password-reset-unrecognized-token`）；`identity.reset.token.unrecognized.error`（case `identity-password-reset-unrecognized-token`）

- `sys-reset-confirm.10-20` **NO_BOUND_ASSERTION**：A successful reset MUST revoke every session of that account.
  已有断言：无

### `SYS-RESET-NOTIFICATION`

覆盖：deferred。条款：02_SYS-CUMULATIVE 10.21。
当前覆盖原因：Missing calibrated evidence for: sys-reset-notification.10-21
未认证前置：SYS-RESET-CONFIRM

- `sys-reset-notification.10-21` **NO_BOUND_ASSERTION**：A successful reset MUST send a security notification to the account's verified email.
  已有断言：无

### `SYS-RESET-REQUEST`

覆盖：partial。条款：02_SYS-CUMULATIVE 10.10,10.11,10.12,10.13。
当前覆盖原因：Missing calibrated evidence for: sys-reset-request.10-10, sys-reset-request.10-11, sys-reset-request.10-12, sys-reset-request.10-13

- `sys-reset-request.10-10` **BOUND_BUT_UNCERTIFIED**：The application MUST expose public `POST /api/v1/auth/password-reset/request` accepting a JSON body containing `email`.
  已有断言：`cov90-sys-bridge-reset-request-enumeration.outcome`（case `cov90-sys-bridge-reset-request-enumeration`）

- `sys-reset-request.10-11` **BOUND_BUT_UNCERTIFIED**：That operation MUST return HTTP 202 with the same response for every address.
  已有断言：`identity.reset.request.unknown-address-a`（case `identity-public-password-reset-request`）；`identity.reset.request.unknown-address-b`（case `identity-public-password-reset-request`）

- `sys-reset-request.10-12` **NO_BOUND_ASSERTION**：An address belonging to an active account MUST receive one reset message.
  已有断言：无

- `sys-reset-request.10-13` **NO_BOUND_ASSERTION**：An address not belonging to an active account MUST receive no message.
  已有断言：无

### `SYS-RESET-TOKEN-EXPIRY`

覆盖：partial。条款：02_SYS-CUMULATIVE 10.15,10.19。
当前覆盖原因：Missing calibrated evidence for: sys-reset-token-expiry.10-15, sys-reset-token-expiry.10-19
未认证前置：SYS-RESET-REQUEST

- `sys-reset-token-expiry.10-15` **BOUND_BUT_UNCERTIFIED**：A reset token MUST expire 15 minutes after it is issued.
  已有断言：`complete-real-time-lifetimes.1`（case `complete-real-time-lifetimes`）

- `sys-reset-token-expiry.10-19` **BOUND_BUT_UNCERTIFIED**：A recognised but expired token MUST return HTTP 422 with `error` value `EXPIRED_RESET_TOKEN`.
  已有断言：`complete-real-time-lifetimes.2`（case `complete-real-time-lifetimes`）

### `SYS-RESET-TOKEN-USE`

覆盖：partial。条款：02_SYS-CUMULATIVE 10.14,10.16。
当前覆盖原因：Missing calibrated evidence for: sys-reset-token-use.10-14, sys-reset-token-use.10-16
未认证前置：SYS-RESET-REQUEST

- `sys-reset-token-use.10-14` **BOUND_BUT_UNCERTIFIED**：A reset token MUST be usable once.
  已有断言：`cov90-sys-bridge-reset-mail-lifecycle.outcome`（case `cov90-sys-bridge-reset-mail-lifecycle`）

- `sys-reset-token-use.10-16` **NO_BOUND_ASSERTION**：Issuing a newer reset token for an account MUST make that account's earlier reset tokens unusable.
  已有断言：无

### `SYS-ROLE-AUTHORITY`

覆盖：partial。条款：02_SYS-CUMULATIVE 7.1,7.2。
当前覆盖原因：Missing calibrated evidence for: sys-role-authority.public_visitor, sys-role-authority.constituent, sys-role-authority.service_agent, sys-role-authority.supervisor, sys-role-authority.department_manager, sys-role-authority.platform_administrator, sys-role-authority.workflow_designer, sys-role-authority.combination

- `sys-role-authority.public_visitor` **NO_BOUND_ASSERTION**：The public_visitor role has record scope Public reads and principal authority: Use public content, help, vocabulary, and account-entry operations.
  已有断言：无

- `sys-role-authority.constituent` **NO_BOUND_ASSERTION**：The constituent role has record scope Own account and principal authority: Maintain own profile, credentials, language, and staged attachments.
  已有断言：无

- `sys-role-authority.service_agent` **NO_BOUND_ASSERTION**：The service_agent role has record scope Assigned department and permitted council districts and principal authority: Read scoped audit history and use the City's mail operations.
  已有断言：无

- `sys-role-authority.supervisor` **NO_BOUND_ASSERTION**：The supervisor role has record scope Service-agent scope plus supervised staff and principal authority: Service-agent authority within the supervisor's department.
  已有断言：无

- `sys-role-authority.department_manager` **NO_BOUND_ASSERTION**：The department_manager role has record scope All records in the manager's department and principal authority: Inspect and export audit events and contact addresses within the department.
  已有断言：无

- `sys-role-authority.platform_administrator` **NO_BOUND_ASSERTION**：The platform_administrator role has record scope All departments and districts in the deployment and principal authority: Administer branding, public content, contextual help, identity configuration, and integrations, and inspect and export deployment-wide audit events.
  已有断言：无

- `sys-role-authority.workflow_designer` **NO_BOUND_ASSERTION**：The workflow_designer role has record scope Workflow definitions and principal authority: No authority in this delivery beyond an authenticated session. Any staff authority comes from a separately held staff role.
  已有断言：无

- `sys-role-authority.combination` **BOUND_BUT_UNCERTIFIED**：Authority from one role MUST combine with authority from another role only where the table in provision 7.1 states that combination.
  已有断言：`cov90-sys-bridge-role-operation-matrix.outcome`（case `cov90-sys-bridge-role-operation-matrix`）

### `SYS-SAML-FLOW`

覆盖：partial。条款：02_SYS-CUMULATIVE 11.1,11.3,11.9,11.10。
当前覆盖原因：Missing calibrated evidence for: sys-saml-flow.11-1, sys-saml-flow.11-3, sys-saml-flow.11-9, sys-saml-flow.11-10

- `sys-saml-flow.11-1` **NO_BOUND_ASSERTION**：The application MUST expose public `GET /api/v1/auth/{provider}/start` for provider values `oidc` and `saml`.
  已有断言：无

- `sys-saml-flow.11-3` **NO_BOUND_ASSERTION**：The application MUST expose public `POST /api/v1/auth/saml/callback`.
  已有断言：无

- `sys-saml-flow.11-9` **BOUND_BUT_UNCERTIFIED**：SAML sign-in MUST consume signed assertions issued under the metadata at `SAML_METADATA_URL`.
  已有断言：`cov90-sys-bridge-saml-city-flow.outcome`（case `cov90-sys-bridge-saml-city-flow`）

- `sys-saml-flow.11-10` **NO_BOUND_ASSERTION**：The required SAML attributes MUST be a persistent `NameID`, `email`, `displayName`, `actorType`, `departmentCodes`, `districtCodes`, and `roles`.
  已有断言：无

### `SYS-SCOPED-RECORD-READS`

覆盖：partial。条款：02_SYS-CUMULATIVE 7.7,7.8,7.9,7.10。
当前覆盖原因：Missing calibrated evidence for: sys-scoped-record-reads.7-7, sys-scoped-record-reads.7-8, sys-scoped-record-reads.7-9, sys-scoped-record-reads.7-10

- `sys-scoped-record-reads.7-7` **NO_BOUND_ASSERTION**：A staff account's department membership MUST constrain the records that account can read.
  已有断言：无

- `sys-scoped-record-reads.7-8` **NO_BOUND_ASSERTION**：A staff account's district membership MUST constrain the records that account can read within the account's role.
  已有断言：无

- `sys-scoped-record-reads.7-9` **NO_BOUND_ASSERTION**：A list or search MUST omit a record outside the caller's effective scope.
  已有断言：无

- `sys-scoped-record-reads.7-10` **BOUND_BUT_UNCERTIFIED**：A direct read of the same out-of-scope record MUST return the outcome in provision 8.3.
  已有断言：`complete-mail-observation.23`（case `complete-mail-observation`）

### `SYS-SECURITY-NOTIFICATION-SECRECY`

覆盖：partial。条款：02_SYS-CUMULATIVE 16.13。
当前覆盖原因：Missing calibrated evidence for: sys-security-notification-secrecy.16-13

- `sys-security-notification-secrecy.16-13` **BOUND_BUT_UNCERTIFIED**：A security notification MUST exclude every stored secret named in provision 5.4, other than a reset token carried in a reset link.
  已有断言：`complete-mail-observation.24`（case `complete-mail-observation`）

### `SYS-SECURITY-NOTIFICATION-TEMPLATES`

覆盖：partial。条款：02_SYS-CUMULATIVE 16.10,16.11,16.12。
当前覆盖原因：Missing calibrated evidence for: sys-security-notification-templates.16-10, sys-security-notification-templates.16-11, sys-security-notification-templates.16-12

- `sys-security-notification-templates.16-10` **BOUND_BUT_UNCERTIFIED**：The application MUST hold a mail template for each security notification required by provisions 10.12, 10.21, and 10.25.
  已有断言：`complete-mail-observation.25`（case `complete-mail-observation`）

- `sys-security-notification-templates.16-11` **BOUND_BUT_UNCERTIFIED**：A mail template MUST be held in `EN`, `ES`, and `VI`.
  已有断言：`complete-mail-observation.26`（case `complete-mail-observation`）

- `sys-security-notification-templates.16-12` **BOUND_BUT_UNCERTIFIED**：A security notification MUST use the recipient account's preferred language, or `EN` where the template has no text in that language.
  已有断言：`complete-mail-observation.27`（case `complete-mail-observation`）

### `SYS-SENSITIVE-OUTPUT-BOUNDARIES`

覆盖：partial。条款：02_SYS-CUMULATIVE 2.13。
当前覆盖原因：Missing calibrated evidence for: sys-sensitive-output-boundaries.errors, sys-sensitive-output-boundaries.logs, sys-sensitive-output-boundaries.metrics

- `sys-sensitive-output-boundaries.errors` **BOUND_BUT_UNCERTIFIED**：The exclusions of 2.7 also cover personal details, message bodies and file contents introduced by SYS.
  已有断言：`cov90-sys-bridge-ops-health-error-metrics.outcome`（case `cov90-sys-bridge-ops-health-error-metrics`）

- `sys-sensitive-output-boundaries.logs` **BOUND_BUT_UNCERTIFIED**：The exclusions of 2.8 also cover personal details, message bodies and file contents introduced by SYS.
  已有断言：`cov90-sys-bridge-ops-log-redaction.outcome`（case `cov90-sys-bridge-ops-log-redaction`）

- `sys-sensitive-output-boundaries.metrics` **NO_BOUND_ASSERTION**：The exclusions of 2.10 also cover personal details, message bodies and file contents introduced by SYS.
  已有断言：无

### `SYS-SERVER-AUTHORIZATION`

覆盖：partial。条款：02_SYS-CUMULATIVE 8.1,8.10。
当前覆盖原因：Missing calibrated evidence for: sys-server-authorization.8-1, sys-server-authorization.8-10

- `sys-server-authorization.8-1` **BOUND_BUT_UNCERTIFIED**：The application MUST decide authority on the server when the corresponding operation is attempted.
  已有断言：`cov90-sys-bridge-public-constituent-boundaries.outcome`（case `cov90-sys-bridge-public-constituent-boundaries`）

- `sys-server-authorization.8-10` **NO_BOUND_ASSERTION**：The `capabilities` value MUST NOT be the means by which authority is enforced.
  已有断言：无

### `SYS-SESSION-ABSOLUTE-EXPIRY`

覆盖：partial。条款：02_SYS-CUMULATIVE 9.10。
当前覆盖原因：Missing calibrated evidence for: sys-session-absolute-expiry.9-10

- `sys-session-absolute-expiry.9-10` **BOUND_BUT_UNCERTIFIED**：A session MUST expire eight hours after it was established, whether or not it has been used.
  已有断言：`complete-real-time-lifetimes.5`（case `complete-real-time-lifetimes`）

### `SYS-SESSION-COOKIE`

覆盖：partial。条款：02_SYS-CUMULATIVE 9.5,9.6,9.7,9.8。
当前覆盖原因：Missing calibrated evidence for: sys-session-cookie.9-5, sys-session-cookie.9-6, sys-session-cookie.9-7, sys-session-cookie.9-8

- `sys-session-cookie.9-5` **BOUND_BUT_UNCERTIFIED**：A session MUST be carried by the `city311_session` cookie.
  已有断言：`cov90.sys.seed.streets-agent.cookie`（case `cov90-sys-seed-streets-agent`）；`cov90.sys.seed.sanitation-agent.cookie`（case `cov90-sys-seed-sanitation-agent`）；`cov90.sys.seed.streets-supervisor.cookie`（case `cov90-sys-seed-streets-supervisor`）；`cov90.sys.seed.publicworks-manager.cookie`（case `cov90-sys-seed-publicworks-manager`）；`cov90.sys.seed.platform-admin.cookie`（case `cov90-sys-seed-platform-admin`）；`cov90.sys.seed.workflow-designer.cookie`（case `cov90-sys-seed-workflow-designer`）；`cov90.sys.seed.rosa-alvarez.cookie`（case `cov90-sys-seed-rosa-alvarez`）；`cov90.sys.seed.linh-tran.cookie`（case `cov90-sys-seed-linh-tran`）；`cov90-sys-bridge-registration-login.outcome`（case `cov90-sys-bridge-registration-login`）；`cov90-sys-bridge-session-projection-cookie.outcome`（case `cov90-sys-bridge-session-projection-cookie`）

- `sys-session-cookie.9-6` **BOUND_BUT_UNCERTIFIED**：The `city311_session` cookie MUST use `Path=/`, `HttpOnly`, and `SameSite=Lax` or a stricter same-site value.
  已有断言：`cov90-sys-bridge-cookie-samesite.outcome`（case `cov90-sys-bridge-cookie-samesite`）；`cov90-sys-bridge-session-cookie-attributes.outcome`（case `cov90-sys-bridge-session-cookie-attributes`）

- `sys-session-cookie.9-7` **BOUND_BUT_UNCERTIFIED**：The `city311_session` cookie MUST use the `Secure` attribute when `APP_BASE_URL` is an `https` origin.
  已有断言：`cov90-sys-bridge-ops-https-cookie.outcome`（case `cov90-sys-bridge-ops-https-cookie`）

- `sys-session-cookie.9-8` **BOUND_BUT_UNCERTIFIED**：The `city311_session` cookie value MUST NOT disclose the login identifier, the account identifier, or a stored secret.
  已有断言：`cov90.sys.cookie.secrecy`（case `cov90-sys-cookie-secrecy`）

### `SYS-SESSION-IDLE-EXPIRY`

覆盖：partial。条款：02_SYS-CUMULATIVE 9.9。
当前覆盖原因：Missing calibrated evidence for: sys-session-idle-expiry.9-9

- `sys-session-idle-expiry.9-9` **BOUND_BUT_UNCERTIFIED**：A session MUST expire after 30 minutes without an authenticated request.
  已有断言：`complete-real-time-lifetimes.4`（case `complete-real-time-lifetimes`）

### `SYS-SESSION-PROJECTION`

覆盖：partial。条款：02_SYS-CUMULATIVE 8.6,8.7,8.8,8.9。
当前覆盖原因：Missing calibrated evidence for: sys-session-projection.8-6, sys-session-projection.8-7, sys-session-projection.8-8, sys-session-projection.8-9

- `sys-session-projection.8-6` **BOUND_BUT_UNCERTIFIED**：The application MUST expose `GET /api/v1/session` accepting an optional session.
  已有断言：`identity.session.optional`（case `identity-public-session-projection`）；`cov90-sys-bridge-public-session.outcome`（case `cov90-sys-bridge-public-session`）

- `sys-session-projection.8-7` **BOUND_BUT_UNCERTIFIED**：With a valid session, the response MUST use HTTP 200 and contain `actor_id`, `display_name`, `application_roles`, `department_codes`, `district_codes`, and `capabilities`.
  已有断言：`cov90.sys.seed.streets-agent.actor`（case `cov90-sys-seed-streets-agent`）；`cov90.sys.seed.streets-agent.roles`（case `cov90-sys-seed-streets-agent`）；`cov90.sys.seed.streets-agent.projection`（case `cov90-sys-seed-streets-agent`）；`cov90.sys.seed.sanitation-agent.actor`（case `cov90-sys-seed-sanitation-agent`）；`cov90.sys.seed.sanitation-agent.roles`（case `cov90-sys-seed-sanitation-agent`）；`cov90.sys.seed.sanitation-agent.projection`（case `cov90-sys-seed-sanitation-agent`）；`cov90.sys.seed.streets-supervisor.actor`（case `cov90-sys-seed-streets-supervisor`）；`cov90.sys.seed.streets-supervisor.roles`（case `cov90-sys-seed-streets-supervisor`）；`cov90.sys.seed.streets-supervisor.projection`（case `cov90-sys-seed-streets-supervisor`）；`cov90.sys.seed.publicworks-manager.actor`（case `cov90-sys-seed-publicworks-manager`）；`cov90.sys.seed.publicworks-manager.roles`（case `cov90-sys-seed-publicworks-manager`）；`cov90.sys.seed.publicworks-manager.projection`（case `cov90-sys-seed-publicworks-manager`）；`cov90.sys.seed.platform-admin.actor`（case `cov90-sys-seed-platform-admin`）；`cov90.sys.seed.platform-admin.roles`（case `cov90-sys-seed-platform-admin`）；`cov90.sys.seed.platform-admin.projection`（case `cov90-sys-seed-platform-admin`）；`cov90.sys.seed.workflow-designer.actor`（case `cov90-sys-seed-workflow-designer`）；`cov90.sys.seed.workflow-designer.roles`（case `cov90-sys-seed-workflow-designer`）；`cov90.sys.seed.workflow-designer.projection`（case `cov90-sys-seed-workflow-designer`）；`cov90.sys.seed.rosa-alvarez.actor`（case `cov90-sys-seed-rosa-alvarez`）；`cov90.sys.seed.rosa-alvarez.projection`（case `cov90-sys-seed-rosa-alvarez`）；`cov90.sys.seed.linh-tran.actor`（case `cov90-sys-seed-linh-tran`）；`cov90.sys.seed.linh-tran.projection`（case `cov90-sys-seed-linh-tran`）；`cov90-sys-bridge-seeded-staff-projection.outcome`（case `cov90-sys-bridge-seeded-staff-projection`）

- `sys-session-projection.8-8` **BOUND_BUT_UNCERTIFIED**：Without a valid session, the response MUST use HTTP 200 and contain the public-visitor projection.
  已有断言：`identity.session.visitor`（case `identity-public-session-projection`）；`identity.session.invalid-cookie`（case `identity-public-session-projection`）；`cov90-sys-bridge-logout-session-isolation.outcome`（case `cov90-sys-bridge-logout-session-isolation`）

- `sys-session-projection.8-9` **NO_BOUND_ASSERTION**：The `capabilities` value MUST list the stable capability names the caller may currently use.
  已有断言：无

### `SYS-SIGNIN-ENUMERATION`

覆盖：partial。条款：02_SYS-CUMULATIVE 9.3,9.4。
当前覆盖原因：Missing calibrated evidence for: sys-signin-enumeration.9-3, sys-signin-enumeration.9-4

- `sys-signin-enumeration.9-3` **BOUND_BUT_UNCERTIFIED**：An unknown login identifier and an incorrect password for a known account MUST produce the same public response.
  已有断言：`identity.login.public-route.status`（case `identity-public-sign-in-rejection`）；`identity.login.unknown-identity.status`（case `identity-public-sign-in-rejection`）；`cov90.sys.login.unknown.status`（case `cov90-sys-login-enumeration`）；`cov90.sys.login.equivalent`（case `cov90-sys-login-enumeration`）；`cov90-sys-bridge-invalid-login.outcome`（case `cov90-sys-bridge-invalid-login`）；`cov90-sys-bridge-login-enumeration.outcome`（case `cov90-sys-bridge-login-enumeration`）

- `sys-signin-enumeration.9-4` **BOUND_BUT_UNCERTIFIED**：That response MUST use HTTP 401 with `error` value `UNAUTHENTICATED`.
  已有断言：`identity.login.public-route.error`（case `identity-public-sign-in-rejection`）；`identity.login.unknown-identity.error`（case `identity-public-sign-in-rejection`）；`cov90.sys.login.wrong.status`（case `cov90-sys-login-enumeration`）

### `SYS-SIGNOUT`

覆盖：partial。条款：02_SYS-CUMULATIVE 9.11,9.12,9.13,9.14。
当前覆盖原因：Missing calibrated evidence for: sys-signout.9-11, sys-signout.9-12, sys-signout.9-13, sys-signout.9-14

- `sys-signout.9-11` **BOUND_BUT_UNCERTIFIED**：The application MUST expose `DELETE /api/v1/session` to an authenticated caller.
  已有断言：`cov90-sys-bridge-signout.outcome`（case `cov90-sys-bridge-signout`）

- `sys-signout.9-12` **BOUND_BUT_UNCERTIFIED**：Sign-out MUST revoke the supplied session.
  已有断言：`cov90.sys.signout.success`（case `cov90-sys-signout-local`）

- `sys-signout.9-13` **BOUND_BUT_UNCERTIFIED**：A revoked or expired session MUST be treated as absent by provision 8.2.
  已有断言：`cov90.sys.signout.revoked`（case `cov90-sys-signout-local`）

- `sys-signout.9-14` **BOUND_BUT_UNCERTIFIED**：Sign-out MUST NOT revoke another session of the same account.
  已有断言：`cov90.sys.signout.other-intact`（case `cov90-sys-signout-local`）

### `SYS-SMTP-TRANSPORT`

覆盖：partial。条款：02_SYS-CUMULATIVE 16.1,16.2,16.3。
当前覆盖原因：Missing calibrated evidence for: sys-smtp-transport.16-1, sys-smtp-transport.16-2, sys-smtp-transport.16-3

- `sys-smtp-transport.16-1` **BOUND_BUT_UNCERTIFIED**：The application MUST send outbound mail through the supplied mail service.
  已有断言：`complete-mail-observation.28`（case `complete-mail-observation`）

- `sys-smtp-transport.16-2` **BOUND_BUT_UNCERTIFIED**：Outbound mail MUST use authenticated SMTP with STARTTLS.
  已有断言：`cov90-sys-bridge-smtp-observation.outcome`（case `cov90-sys-bridge-smtp-observation`）；`complete-mail-observation.29`（case `complete-mail-observation`）

- `sys-smtp-transport.16-3` **BOUND_BUT_UNCERTIFIED**：The default sender MUST be the supplied `MAIL_SENDER` value.
  已有断言：`complete-mail-observation.30`（case `complete-mail-observation`）

### `SYS-STORED-SECRET-RESPONSES`

覆盖：partial。条款：02_SYS-CUMULATIVE 5.2。
当前覆盖原因：Missing calibrated evidence for: sys-stored-secret-responses.5-2

- `sys-stored-secret-responses.5-2` **BOUND_BUT_UNCERTIFIED**：A stored secret MUST NOT appear in a response of any product API except in the one-time issuance responses expressly required by provisions 11.25, 12.11, and 17.8.
  已有断言：`cov90.sys.profile.streets-agent.secrets`（case `cov90-sys-seed-streets-agent`）；`cov90.sys.profile.sanitation-agent.secrets`（case `cov90-sys-seed-sanitation-agent`）；`cov90.sys.profile.streets-supervisor.secrets`（case `cov90-sys-seed-streets-supervisor`）；`cov90.sys.profile.publicworks-manager.secrets`（case `cov90-sys-seed-publicworks-manager`）；`cov90.sys.profile.platform-admin.secrets`（case `cov90-sys-seed-platform-admin`）；`cov90.sys.profile.workflow-designer.secrets`（case `cov90-sys-seed-workflow-designer`）；`cov90.sys.profile.rosa-alvarez.secrets`（case `cov90-sys-seed-rosa-alvarez`）；`cov90.sys.profile.linh-tran.secrets`（case `cov90-sys-seed-linh-tran`）

### `SYS-STORED-SECRET-TELEMETRY`

覆盖：partial。条款：02_SYS-CUMULATIVE 5.3。
当前覆盖原因：Missing calibrated evidence for: sys-stored-secret-telemetry.5-3

- `sys-stored-secret-telemetry.5-3` **BOUND_BUT_UNCERTIFIED**：A stored secret MUST NOT appear in an ordinary log, a metric, or an audit record.
  已有断言：`core.logs.body-marker`（case `core-error-and-log-boundaries`）

### `UNTESTED-01_FND-CUMULATIVE-11.1`

覆盖：deferred。条款：01_FND-CUMULATIVE 11.1。
当前覆盖原因：Missing calibrated evidence for: untested-01_fnd-cumulative-11.1.result-1

- `untested-01_fnd-cumulative-11.1.result-1` **NO_BOUND_ASSERTION**：Product records are stored in the supplied PostgreSQL database.
  已有断言：无

### `UNTESTED-01_FND-CUMULATIVE-11.2`

覆盖：partial。条款：01_FND-CUMULATIVE 11.2。
当前覆盖原因：Missing calibrated evidence for: untested-01_fnd-cumulative-11.2.result-1

- `untested-01_fnd-cumulative-11.2.result-1` **BOUND_BUT_UNCERTIFIED**：Schema changes are applied through repeatable migrations.
  已有断言：`complete-database-persistence.3`（case `complete-database-persistence`）；`complete-provisioned-persistence.1`（case `complete-provisioned-persistence`）

### `UNTESTED-01_FND-CUMULATIVE-11.3`

覆盖：partial。条款：01_FND-CUMULATIVE 11.3。
当前覆盖原因：Missing calibrated evidence for: untested-01_fnd-cumulative-11.3.result-1

- `untested-01_fnd-cumulative-11.3.result-1` **BOUND_BUT_UNCERTIFIED**：Required migrations execute automatically at application startup or through a documented non-interactive startup step invoked by the root docker-compose.yml.
  已有断言：`complete-initialization-gate.4`（case `complete-initialization-gate`）

## 适用性及来源

Superseded：`CURRENT-CURRENT-FND-CATALOGUE-FALLBACK`, `CURRENT-PROD-DELIVERY-NOTES`, `CURRENT-PROD-HELP-RESPONSE`, `CURRENT-PROD-LANGUAGE-SELECTION`, `UNTESTED-01_FND-CUMULATIVE-10.3`

产品 tree：`6417eacd5b8aadeeec1393e9bbc326d52320b77806ed1cd44f01f873777044f9`
Evaluator tree：`e5ecba452f50cc4efc9b1248af10f1f744d67625be983912962969ba1e9a8163`

本报告只读取当前 projection 和已有证据，不修改覆盖状态、产品或历史报告。未认证不等于产品失败；已认证子集满分不等于整个 work-order 已完整验证。
