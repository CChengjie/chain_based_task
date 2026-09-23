# SYS 代码质量检验报告

日期：2026-09-23。评测基于 `origin/evaluation` 最新版本与 `origin/main` 合并后的工作树（合并提交 `0c1957d`）。命令：`bash ./run.sh --validate-only`、`bash ./run.sh --release`，以及 ref-answer 的 `go test ./...`、`go test -race ./cmd/app` 和 `go vet ./cmd/app`。

## 结果

| 检查 | 原始运行 | 第一轮修复 | 第二轮修复 | 第三轮修复 | 第四轮修复 | 第五轮修复 |
| --- | --- | --- | --- | --- | --- | --- |
| evaluator 配置 | PASS | PASS | PASS | PASS | PASS | PASS |
| Go 测试、静态检查 | PASS | PASS | PASS | PASS | PASS | PASS |
| release gate | RELEASE_FAIL（40） | RELEASE_FAIL（40） | RELEASE_FAIL（40） | RELEASE_FAIL（40） | RELEASE_FAIL（40） | RELEASE_FAIL（40） |
| B | 21.23/100 | 21.23/100 | 21.23/100 | 21.23/100 | 21.23/100 | 21.23/100 |
| ref-answer | 21.23/100 | 57.07/100 | 74.91/100 | 79.88/100 | 81.99/100 | 83.04/100 |
| ref 当前 active 合同 | 2/13 | 8/13 | 10/13 | 12/13 | 12/13 | 12/13 |
| ref 继承 active 合同 | 6/37 | 10/37 | 18/37 | 19/37 | 21/37 | 22/37 |
| ref 当前断言 | 22/341 | 121/341 | 227/341 | 236/341 | 245/341 | 245/341 |
| ref 继承断言 | 88/429 | 125/429 | 204/429 | 212/429 | 251/429 | 254/429 |

本地证据目录：原始 `evidence/.release-20260923070856-66620-552311691/`；账户修复 `.release-20260923082314-43509-278328963/`；配置与 Compose `.release-20260923083607-30272-91739318/`；交付说明与种子凭据 `.release-20260923084948-17122-2774231591/`；类型化未知路由 `.release-20260923090032-35904-573729232/`；请求关联 `.release-20260923090948-54672-292923600/`。各目录包含 `report.md`、ref `summary.json`、`assertions.jsonl` 和请求记录；生成的证据未纳入提交。

## 已修复

公开账户注册、字段与密码校验、散列存储、语言偏好，以及启动配置校验和 Compose 运行拓扑，推动当前 active 合同从 2/13 提升到 10/13。交付说明补齐后达到 12/13；种子账户实际使用 `SEED_STAFF_PASSWORD` 的散列。未知 `/api/` 路由的类型化 404 和请求关联 ID 选择把继承 active 合同提升至 22/37。Go 测试与 race 检查通过。

## 主要缺口

- 继承的 FND 基础仍不完整：健康响应、请求关联、metrics 认证、公开帮助与词汇表、迁移与 PostgreSQL 记录持久化等仍有失败。
- 第四次 release 的唯一当前 active 失败合同是 `SYS-DELIVERY-MIGRATION-MODE`；真实 PostgreSQL 迁移尚未实现，不能声明合规。
- 当前阶段仍有大量 partial/deferred 合同未由 active 断言验收；83.04/100 不表示 SYS behavior contract 整体满足。
- `go vet` 和 evaluator 的配置校验通过只证明代码可静态分析、评测配置有效，不能替代行为验收。

## 后续验证

迁移与持久化必须接入真实 PostgreSQL，并同时修复上述 FND 继承基础；不应以静态声明替代运行行为。
