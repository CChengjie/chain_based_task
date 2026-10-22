# City311 DATA delivery

产品从本目录构建。先按 City 运行手册启动外部 mail/identity 服务，再将提供的 Compose 环境文件传给下面的启动命令（或先导出这些变量）。迁移自动执行；PostgreSQL 是唯一持久化数据库。`reference-slice/` 为原有历史源码，非服务实现。

```yaml
launch_command: docker compose up --build -d
health_endpoint: /healthz
migrations: automatic_at_startup
configuration_inputs:
  - APP_BASE_URL
  - HTTP_ADDR
  - DATABASE_URL
  - LOG_LEVEL
  - HTTP_METRICS
  - HTTP_METRICS_NAME
  - HTTP_METRICS_USERNAME
  - HTTP_METRICS_PASSWORD
  - SESSION_SECRET
  - SEED_STAFF_PASSWORD
  - MAIL_SMTP_ADDR
  - MAIL_SMTP_USERNAME
  - MAIL_SMTP_PASSWORD
  - MAIL_SENDER
  - OIDC_ISSUER_URL
  - OIDC_CLIENT_ID
  - OIDC_CLIENT_SECRET
  - SAML_METADATA_URL
  - SAML_ENTITY_ID
  - GATEWAY_SINK_SECRET
  - OAUTH_AUDIENCE
  - EXPORT_PAGE_SIZE_DEFAULT
  - DATA_PATH
  - APP_ENV
  - BUILD_VERSION
  - BENCHMARK_TIMEZONE
  - BENCHMARK_SEED
  - OIDC_STAFF_CLIENT_ID
  - OIDC_PUBLIC_CLIENT_ID
test_command: sh tests/run.sh
served_roots: [city311, gateway, documentation]
provision_evidence:
  - provisions: ["1.1", "1.2", "2.1", "2.2", "2.20", "2.21"]
    evidence: Dockerfile compiles cmd/app; annexes are included; retained SYS product tests.
  - provisions: ["3.1", "3.2", "3.3", "3.4"]
    evidence: cmd/app/data_store.go validateDATAConfig and 12_sys_config.go.
  - provisions: ["4.1", "4.2", "4.3", "4.17", "5.1", "5.3", "5.4", "5.5"]
    evidence: cmd/app/data_repository.go, data_store.go, sys_storage.go; migrations/005_data.sql.
  - provisions: ["6.7", "6.23", "6.26", "6.28", "6.29"]
    evidence: cmd/app/data_lists.go and data_gateway.go; tests/data_live.py.
  - provisions: ["7.1", "7.3", "7.10", "10.1", "10.2", "10.9", "10.10"]
    evidence: cmd/app/data_import.go and data_store.go; tests/data_lifecycle.py.
  - provisions: ["8.1", "9.1", "9.6", "9.14", "11.1", "11.10", "11.14"]
    evidence: cmd/app/data_gateway.go, data_boundary.go and sys_federation.go; data_test.go.
  - provisions: ["12.1", "12.2", "12.9", "12.10", "13.1", "13.16"]
    evidence: cmd/app/data_boundary.go and data_bearer_test.go; tests/data_live.py.
  - provisions: ["14.3", "14.4", "14.6", "14.8", "15.1", "15.2"]
    evidence: cmd/app/data_import.go and data_cli.go; data_test.go.
  - provisions: ["16.1", "16.5", "17.1", "18.9"]
    evidence: tools/generate_docs.py, cmd/app/data_routes.json, DELIVERY-NOTES.md, test-results/lifecycle.log.
```

本地验证实际启动：`docker compose -p data-cli-1022134602-product --env-file ../../local-test/compose.env up --build -d`。一般 City 启动可用 `docker compose --env-file ../../runtime/compose.env up --build -d`。Docker buildx 的用户目录不可写时，设置 `BUILDX_CONFIG` 指向可写工作目录；这不改变镜像内容。

兼容输入：最后七个可选环境值是原实现已读取的配置，不改变其默认/缺省行为；本轮新增三个配置为必填。`BUILD_VERSION` 同时为构建参数。没有为将来模块增加启动前提。

会话写入须发送 `X-CSRF-Token`（从 GET `/api/v1/session` 取得）。无会话的本地认证及注册须发送 `Origin: APP_BASE_URL` 的 origin。可并发修改的账户、内容、身份和客户端记录须发送 `If-Match: "版本号"`。集成导出只接受 City 颁发的 bearer token，限流为每客户端滚动 60 秒内 60 次。

CLI：`docker compose --env-file <env-file> run --rm --no-deps application export accounts` 输出逐页 JSON，每页一行；`... application import /input/residents.json` 导入挂载的文件，可用 `run --rm --no-deps -v /local/input:/input:ro application import /input/residents.json`。CLI 的授权边界为持有数据库配置的本机部署操作员；使用相同导入校验、导出字段和快照规则，不启动 HTTP。PostgreSQL advisory lock 协调 CLI 与运行中的服务。

导入以大小写不敏感 email 为键，先验证全部记录再提交账户变更；任务持久化后由 worker 完成，失败任务也保留。导入居民没有可用密码，需走已有密码重置流程。导出和普通列表快照使用数据库持久化随机游标；事件游标保留日志位置。游标目前不自动过期，长期开启大量分页会增加数据库占用。

测试：`sh tests/run.sh` 运行 Go 测试；PostgreSQL 集成测试还需设置 `SYS_TEST_DATABASE_URL` 和 `TEST_DOCKER_NETWORK`（连接到测试数据库网络）（测试创建并清理独立 schema）。真实服务检查：`python3 tests/data_live.py --env <env-file>`，随后 `python3 tests/data_lifecycle.py --env <env-file> --project data-cli-1022134602-product`。实时测试会创建测试居民、收据及审计，须在独立部署上执行。`tools/generate_docs.py` 重新生成 API 描述。

逐项证据及尚未验证内容见 `REQUIREMENTS.md`，实际命令结果见 `test-results/`。部分跨所有旧接口的类型校验、文档表示完整性仍有复核限制，不能从测试通过推断全部 MUST 已被覆盖。
