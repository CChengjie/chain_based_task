# City311 FND server foundation

Go 1.23 源码构建，PostgreSQL 16 持久化，单个 application 可执行程序。无旧产品代码或预构建产品。翻译附件、SQL 迁移均嵌入可执行文件。

```yaml
launch_command: docker compose --env-file ../../runtime/compose.env up --build -d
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
test_command: go test ./...
provision_evidence:
  - provisions: ["1.1", "1.2", "1.4", "1.5", "1.7", "1.8", "2.1", "2.2", "2.3", "2.4", "2.5"]
    evidence: Dockerfile, go.mod, go.sum, main.go, annexes/translation-catalogue.json; evidence/build-default.log and evidence/build-override.log
  - provisions: ["3.1", "3.2", "3.3", "3.4", "3.5", "3.6", "3.7", "3.8", "3.9", "3.10", "3.11", "3.12"]
    evidence: docker-compose.yml; tests/lifecycle.py; evidence/lifecycle-results.txt (host port override documented below)
  - provisions: ["4.1", "4.2", "4.3", "4.4", "4.5", "4.6"]
    evidence: config.go, config_test.go; executable validation in tests/lifecycle.py
  - provisions: ["5.1", "5.5", "5.6", "5.7", "5.8", "5.9", "5.10", "5.11", "5.12", "14.5", "14.6"]
    evidence: store.go, http.go; real outage/recovery and fresh startup in tests/lifecycle.py
  - provisions: ["6.1", "6.2", "6.3", "6.4", "7.1", "7.2", "7.3", "7.4", "7.5", "7.6", "14.3"]
    evidence: http.go, http_test.go; evidence/application-requests.jsonl
  - provisions: ["8.1", "8.2", "8.3", "8.4", "8.5", "8.6", "8.7", "8.8", "8.9"]
    evidence: http.go; TestMetricsAuthenticationCountingAndBounds and live metrics assertions
  - provisions: ["9.1", "9.2", "9.3", "10.1", "10.2", "10.3"]
    evidence: main.go; tests/lifecycle.py tests real SIGTERM, body/database blocking, restart and named-volume recreation; source audit for outbound network boundary
  - provisions: ["11.1", "11.2", "11.3", "11.4", "11.5", "11.6", "11.7", "11.8", "11.9"]
    evidence: migrations/001_foundation.sql, store.go, store_integration_test.go; evidence/provision-baseline.json
  - provisions: ["12.1", "12.2", "12.3", "12.4", "12.5", "12.6", "12.7", "12.8", "12.9", "12.10", "12.11", "12.12", "12.13", "12.15", "12.16", "12.17", "12.18", "12.19", "12.20", "12.21", "12.22", "12.23"]
    evidence: annexes/translation-catalogue.json, http.go, store.go, http_test.go, store_integration_test.go
  - provisions: ["13.1", "13.2", "13.3", "13.4", "13.5", "13.6", "13.7", "13.8", "13.9"]
    evidence: DELIVERY-NOTES.md and REQUIREMENT-CHECKLIST.md
```

## 启动与持久化

所有命令均从本交付根目录运行。运行环境从所给 env 文件传入，未将其凭据写入源码或镜像。Compose 的宿主端口取 APP_PORT；容器发布目标默认 8080，可用仅部署层的 CONTAINER_HTTP_PORT 覆盖以匹配改变后的 HTTP_ADDR 端口。这不是新增应用活动输入。BUILD_VERSION 仅在编译时使用；运行期修改它不会改变身份。

后台每次用三秒期限的事务执行迁移和首次预置；失败后每秒重试。事务级 advisory lock 串行化迁移，唯一约束与 ON CONFLICT DO NOTHING 保留现有记录。成功提交后才允许健康，健康检查实时 Ping 数据库，最多两秒。帮助与状态标签从 PostgreSQL 读取，不用内存固定响应替代持久化。

普通 `docker compose down` 保留 named volume；不要用 `down -v` 删除需要保留的数据。应用不连接其他公共服务，没有遥测、邮件或外部身份系统。请求日志始终输出，不因 LOG_LEVEL 抑制强制完成事件。未匹配路径归一为 /unmatched，帮助路径使用模板；非标准方法归为 OTHER，避免将调用者数据记录为标签。

SIGTERM 首先关闭监听，允许已进入的请求最多七秒完成，然后强制关闭连接；数据库 Close 最多等待 500ms。读请求期限五秒、SQL 请求期限两秒，避免慢请求阻止退出。没有测试专用产品接口。

## 测试与证据

- 常规命令：`go test ./...`。未设置 TEST_DATABASE_URL 时，两个 PostgreSQL 用例明确跳过，不能视为集成通过。
- PostgreSQL 集成：向专属 PostgreSQL 提供 TEST_DATABASE_URL 后运行 `go test ./...` 和 `go test -race -v ./...`。测试每次创建唯一 schema 并清理该 schema，不触碰其他数据库或项目。
- 完整构建、真实数据库、故障与生命周期测试：`python3 tests/lifecycle.py --project c311-fnd-w71si0ws-release --port 28172`。该脚本要求自己独占的全新项目/数据卷；复测请换一个专属 project 名或仅清理自己确认可丢弃的测试卷。所有等待均有明确上限，断言失败立即报错。
- 无宿主 Go 时，脚本构建 Dockerfile 的 source 阶段为测试镜像，在其交付根目录 /src 执行上述 Go 命令；带数据库的容器仅加入该测试 project 的网络，并通过环境变量传入 TEST_DATABASE_URL。日志分别见 evidence/unit-tests.log、evidence/postgres-tests.log。
- 实测状态与未验证项：见 REQUIREMENT-CHECKLIST.md 和 evidence/lifecycle-results.txt；最终记录以脚本完成结果为准。

本次实际 Go 工具链为 go1.23.12 linux/arm64。在已构建的测试镜像上执行的命令为：

```console
docker run --rm c311-fnd-w71si0ws-release-tests sh -c 'go test ./... && go vet ./...'
set -a; . ../../runtime/compose.env; set +a
TEST_DATABASE_URL="$DATABASE_URL" docker run --rm --network c311-fnd-w71si0ws-release_default -e TEST_DATABASE_URL c311-fnd-w71si0ws-release-tests sh -c 'go test ./... && go test -race -v ./...'
```

最终实测：空库至健康 0.998s；停止 PostgreSQL 后 0.147s 返回 503；恢复后 1.283s 健康。已进入请求正常完成、持续不完整 body、数据库锁阻塞三种 SIGTERM 退出耗时分别为 0.137s、4.974s、2.262s。重启、重建应用、保留卷的完整 down/up 后帮助内容、ID、版本及时间戳完全相同，另行提交的测试记录同样保留。

最后补充的实际运行凭据多输入面探测和错误未来配置健康启动分别记录在 evidence/credential-probes.json、evidence/future-config.json，相同断言已加入生命周期脚本。首次 metrics 抓取缺少标签样本的问题有失败→通过的回归记录：evidence/metrics-regression-before.log、evidence/metrics-regression-after.log。没有把已通过的驱动边界测试声称为修复了真实缺陷。

指定宿主端口 18080 已被其他资源占用，原始 Compose 启动在端口发布阶段失败（evidence/compose-build.log）。未停止或检查占用方；一次随后错误的健康探测命中了该端口的非本项目响应，该响应未用作实现参考或证据。隔离验证只覆盖 APP_PORT/APP_BASE_URL 为 28172，其余供应运行值保持不变；18080 原样发布成功尚未验证。交付默认启动命令未改写供应 runtime 文件。

网络限制通过源代码、依赖和 scratch 运行镜像审查核对，未进行内核级全量抓包。没有声称所有可能输入均已穷举；具体已运行覆盖见逐项清单与测试源码。
