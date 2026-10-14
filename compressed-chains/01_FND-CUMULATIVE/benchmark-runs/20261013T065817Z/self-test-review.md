# 新生成项目自测证据核验

本核验只读取提交产物、测试源码及 `events-resumed.jsonl`；未执行候选代码、未修改候选、未运行 evaluation，也未向开发 CLI 反馈结果。以下是自测证据审查，不是独立评测成绩。

## 确实运行过的测试

- 最终产品源码修改是 `http.go` 的首个 metrics 抓取修复（CLI 事件 84）。事件 89 随后完整执行 `python3 tests/lifecycle.py --project c311-fnd-w71si0ws-release --port 28172`，退出码 0；该项目名称中的 `release` 只是开发自测资源名，不是 evaluation 的 `--release`。
- Docker 分别构建默认版本和覆盖版本，并在无网络、无数据库和无运行配置条件下执行 `version`。实际 Go 为 `go1.23.12 linux/arm64`。
- `go test ./...`、`go vet ./...` 确实运行。无 `TEST_DATABASE_URL` 的普通测试会跳过两个 PostgreSQL 用例，不能据该轮推断集成通过。
- 另一次明确传入 `TEST_DATABASE_URL`，在本次专属 PostgreSQL 网络内运行 `go test ./... && go test -race -v ./...`。`evidence/postgres-tests.log` 明确记录 `TestPostgresProvisionAndAllContent`、`TestPostgresTransactionsTimeoutAndRecovery` 均 PASS，无 SKIP。这是实际数据库集成证据。
- 最终生命周期记录覆盖：八输入的缺失/空值/代表性格式错误；空库迁移预置；八帮助键 × 三语言及词汇；请求日志、metrics、语言偏好；重启、重建及保留卷的 down/up；数据库停启；三种 SIGTERM 场景。记录耗时：空库健康 0.998 秒、停库后 503 为 0.147 秒、恢复 1.283 秒；关闭分别为 0.137 / 4.974 / 2.262 秒。
- metrics 回归存在真实 FAIL → PASS 记录。driver 回归 before 已 PASS，交付说明未将其冒充真实修复。

## 最终版本与覆盖边界

1. 清单确有 168 个不同条款/子项/表格行；这是追踪行数，不是 168 个独立动态测试，也不等于 168 项外部认证通过。多数条目复用同一测试组。
2. 事件 89 之后仅改动生命周期测试和文档，未再修改 Go 产品源码。但最终 `lifecycle.py` 新增两组检查后没有整份重跑；新增凭据输入面检查和错误未来配置健康启动分别以临时 Python 命令实际通过（事件 93、97，见 `credential-probes.json`、`future-config.json`）。因此应表述为“最终产品通过完整生命周期，随后补充探测通过”，不能声称“最终测试脚本逐行完整重跑通过”。新增实际凭据探测单独记录了响应/普通日志检查，没有同时保存该次注入后的 metrics 抓取证据。
3. 10.3 出站边界仅有源码、依赖和 scratch 镜像审查；没有动态连接观测或抓包，不能证明所有已运行阶段均无违规连接。清单已明确披露该限制。
4. 原供应端口 18080 被占用；成功生命周期使用 28172，仅覆盖 APP_PORT/APP_BASE_URL 的相应替换。3.1、3.9、3.12 已披露原样端口发布未验证。端口碰撞本身不证明产品不合规。
5. 11.8 “预置完成前不得 HTTP 200”有内部 readiness、迁移锁阻塞及真实空库启动测试；自测未展示在实际容器启动期间阻塞预置并连续采样公共 `/healthz` 的完整证据。该条“无已知缺口”不宜解释为已完整验证所有启动时序。
6. 构建日志、成功测试和 CLI 顺序能够支持最终 Go 源码受测；自测本身没有单独保存“全部最终文件哈希 ↔ 测试镜像”的完整绑定，最终冻结哈希应由父任务另行保存。

## 结论

提交包含有效且实际执行的 PostgreSQL、race、Docker 生命周期自测，不能说这些集成只被跳过。仍有出站动态观测、原端口发布及启动时序等证据边界；不能仅凭清单的通过文字宣称全部 work-order 已被完整验证。本轮按首次评分协议保持产物不变，交由外部 evaluation 给出首次实际成绩。
