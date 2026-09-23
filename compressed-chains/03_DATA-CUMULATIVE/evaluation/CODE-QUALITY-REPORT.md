# DATA 代码质量检验报告

日期：2026-09-23。评测基于 `origin/evaluation` 最新版本与 `origin/main` 合并后的工作树（合并提交 `0c1957d`）。命令：`bash ./run.sh --validate-only`、`bash ./run.sh --release`、ref-answer 的 `go test ./...` 与 `go vet ./cmd/app`。

## 结果

| 检查 | 原始运行 | 修复后复测 |
| --- | --- | --- |
| evaluator 配置 | PASS | PASS |
| Go 测试、静态检查 | PASS | PASS |
| release gate | RELEASE_FAIL（40） | RELEASE_FAIL（40） |
| B | 25.00/100 | 25.00/100 |
| ref-answer | 25.00/100 | 45.00/100 |
| ref 当前 active 合同 | 4 项中 1 项通过 | 4 项中 2 项通过 |
| ref 当前断言 | 7/35 | 19/35 |
| ref 继承断言 | 22/410 | 48/410 |

原始报告：[第一次 release](evidence/.release-20260923070853-66621-2236128750/report.md)；复测报告：[第二次 release](evidence/.release-20260923072424-7188-1937915787/report.md)。各运行目录保留 `summary.json`、`assertions.jsonl`、请求和容器证据。

## 已修复

`DATA-PROV-8-4`：未服务的 `/api/system`、`/api/compose`、`/api/automation`、`/api/federation`、`/api/discovery` 现在返回 JSON `NOT_FOUND`，而不是默认的纯文本 404。10 个对应断言在复测中全部通过；新增 Go 回归测试覆盖状态码、错误码和响应信封。

## 未解决

- `DATA-PROV-8-3`：`/api/docs`、gateway models 与账户导出并未真正实现，仍不能按合同对外服务。不能用空壳 200/401 代替授权和数据行为。
- `DATA-PROV-17-1`：交付根目录缺 `DELIVERY-NOTES.md`，且配置/迁移信息尚需与真实部署一致。
- 继承的 FND/SYS 基础仍明显不完整，公开帮助、语言偏好和 SYS 注册等接口失败。DATA ref 的 410 个继承断言中仅 48 个通过。
- 得分仅覆盖 evaluator 的 active 合同；其余 partial/deferred 合同不等于已通过。release 仍为失败，不能宣称 DATA 合同满足。

后续应先补全累计基础，再实现真实的 DATA 根服务与交付文件，并重跑本目录的 release 评测。
