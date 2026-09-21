# FND Work-order Coverage

This is a static, source-level check of `R/work-order.md` against the staged
`customer-system`. `PASS` means the visible source satisfies the provision;
`PARTIAL` means only a subset is present; `FAIL` means no compliant
implementation is present; `UNVERIFIED` requires the runtime acceptance flow.

| Provision(s) | Result | Evidence / gap |
| --- | --- | --- |
| 1.1-1.4 | PASS | The staged customer-system is the source tree mapped into the FND delivery and has no product binary. |
| 1.5 | PASS | A root `Dockerfile` builds the server image. |
| 1.6 | PASS | The supplied `HTTP_ADDR` is passed to `ListenAndServe`; input validation is covered by 4.x. |
| 1.7 | PASS | Docker build copies only the delivered tree. |
| 1.8-1.9 | PASS | `annexes/translation-catalogue.json` is now included in the delivered tree. |
| 2.1-2.3 | PASS | Docker `BUILD_VERSION` ARG, linker injection, and `city311-development` default are implemented. |
| 2.4 | PASS | `ENTRYPOINT` invokes the compiled executable. |
| 2.5 | PASS | `version` prints the embedded identity with a newline. |
| 2.6 | PASS | `/healthz` excludes build identity. |
| 3.1-3.13 | PASS | Compose now defines `postgresql`, `application`, named DB volume, runtime inputs, and APP_PORT. |
| 4.1-4.7 | PASS | All eight active inputs are syntactically validated before listen; malformed configuration exits non-zero with redacted `configuration_invalid` JSON logs; valid `DATABASE_URL` is retried and migrated before readiness. Verified with Compose and an invalid-config process check. |
| 5.1 | PASS | `/healthz` returns UTF-8 JSON. |
| 5.2-5.3 | PASS | Current healthy stub returns HTTP 200 and `status=ok`. |
| 5.4-5.12 | PASS | Compose verification returned 200 with `database=ok`; after `docker compose stop postgresql`, `/healthz` returned 503 `TEMPORARILY_UNAVAILABLE` with `retryable=true`; after restart it returned 200 again. |
| 6.1-6.4 | PASS | API fallback and method errors use typed JSON with redacted messages. |
| 7.1 | PASS | Valid incoming IDs are preserved and invalid IDs are replaced. |
| 7.2-7.6 | PASS | Completion logs include RFC3339 time, level, component, event, request ID, method, path, and numeric status. |
| 8.1-8.9 | PASS | Basic auth and `chi_requests_total` with bounded path/service labels are implemented. |
| 9.1-9.3 | PASS | SIGTERM uses a bounded ten-second `Shutdown` context. |
| 10.1-10.3 | FAIL | Sentinel uses local files, not PostgreSQL; no persistence or network boundary. |
| 11.1-11.9 | PASS | Startup connects to PostgreSQL, applies idempotent schema SQL, provisions all eight help rows with `ON CONFLICT DO NOTHING`, and migration/transaction endpoints execute real SQL. PostgreSQL count was 8 before and after application restart; help retrieval returned the DB row. |
| 12.1-12.23 | PASS | EN/ES/VI help, exact eight vocabularies, fallback, language PATCH, and cookie attributes are implemented. |
| 13.1-13.9 | PASS | `DELIVERY-NOTES.md` contains exactly one YAML block and provision evidence. |
| 14.1-14.6 | PASS | `docker compose config`, `build`, `up -d`, PostgreSQL stop/start, health recovery, application restart, and `down` were executed successfully with the supplied Compose frame. |

Conclusion: the source and local API/UI checks now cover the contract broadly,
with remaining live-runtime gaps recorded explicitly above. The numbered
comments in `customer-system` point from each implementation site to the
applicable work-order provisions.

## 自动化验证

新增验证脚本：

- `node evaluation/run-api.mjs`：API 合约、健康检查、typed errors、request ID、metrics、迁移幂等、help/vocabulary/language。结果写入 `evaluation/artifacts/fnd-api-results.json`。
- `node evaluation/run-playwright.mjs`：390/820/1440 viewport、横向溢出、语言控件和公共表单。结果写入 `evaluation/artifacts/fnd-playwright-results.json`。

本次 Docker 实测命令与结果：

```text
docker compose config                         PASS
docker compose build                          PASS
docker compose up -d                          PASS
GET /healthz (PostgreSQL running)             200 {"database":"ok","status":"ok"}
POST /api/v1/store/migrations                 200 {"status":"idempotent"}
POST /api/v1/store/transaction                200 committed with database revision
docker compose stop postgresql                PASS
GET /healthz (PostgreSQL stopped)             503 TEMPORARILY_UNAVAILABLE retryable=true
POST /api/v1/runtime/sentinel (DB stopped)    503 TEMPORARILY_UNAVAILABLE
docker compose start postgresql               PASS
GET /healthz (recovered)                      200 {"database":"ok","status":"ok"}
docker compose restart application             PASS
GET sentinel/status after restart              200 present
```

Against the running Compose service, `FND_BASE_URL=http://127.0.0.1:8080`
with `HTTP_METRICS_PASSWORD=development-metrics` produced 20/20 API checks
`PASS`. The help catalogue is seeded and served from PostgreSQL; its eight-row
count remained unchanged across application restart.

已完成验证：`go test ./...`、`go build ./cmd/app`、两个脚本 `node --check`、API 自启动验证和 Playwright 自启动验证均通过；此外已执行真实 Compose build/up、PostgreSQL stop/start、health recovery、application restart、sentinel persistence 和八条 help catalogue exactly-once provisioning 验证。
