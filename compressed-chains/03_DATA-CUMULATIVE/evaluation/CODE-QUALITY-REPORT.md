# DATA 代码质量检验报告

日期：2026-09-23。评测基于 `origin/evaluation` 最新版本与 `origin/main` 合并后的工作树（合并提交 `0c1957d`）。命令：`bash ./run.sh --validate-only`、`bash ./run.sh --release`、ref-answer 的 `go test ./...` 与 `go vet ./cmd/app`。

## 结果

| 检查 | 原始运行 | 边界修复 | 交付文件复测 | 分页修复复测 |
| --- | --- | --- | --- | --- |
| evaluator 配置 | PASS | PASS | PASS | PASS |
| Go 测试、静态检查 | PASS | PASS | PASS | PASS |
| release gate | RELEASE_FAIL（40） | RELEASE_FAIL（40） | RELEASE_FAIL（40） | RELEASE_FAIL（40） |
| B | 25.00/100 | 25.00/100 | 25.00/100 | 25.00/100 |
| ref-answer | 25.00/100 | 45.00/100 | 60.00/100 | 60.00/100 |
| ref 当前 active 合同 | 1/4 | 2/4 | 3/4 | 3/4 |
| ref 当前断言 | 7/35 | 19/35 | 20/35 | 20/35 |
| ref 继承断言 | 22/410 | 48/410 | 48/410 | 48/410 |

本地证据目录：原始 `evidence/.release-20260923070853-66621-2236128750/`；边界复测 `.release-20260923072424-7188-1937915787/`；交付文件 `.release-20260923082842-16740-8492538/`；分页复测 `.release-20260923084454-48938-2967931349/`。各目录保留 `report.md`、`summary.json`、`assertions.jsonl`、请求和容器证据；生成的证据未纳入提交。

## 已修复

`DATA-PROV-8-4`：未服务的 `/api/system`、`/api/compose`、`/api/automation`、`/api/federation`、`/api/discovery` 现在返回 JSON `NOT_FOUND`，而不是默认的纯文本 404。10 个对应断言在复测中全部通过；新增 Go 回归测试覆盖状态码、错误码和响应信封。

`DATA-PROV-17-1`：新增非空 `DELIVERY-NOTES.md`，明确当前适配器的启动方式、已交付范围及未完成的迁移/OAuth/导出要求。文件存在性断言通过；17.2-17.10 尚未满足，不作完整交付声明。

`DATA-02.3`：导出接口现在能消费自己生成的下一页令牌，拒绝畸形令牌和畸形 page_size；请求更新在写锁内重新读取当前版本，防止并发陈旧写覆盖。Go 回归测试和 race 检查通过。该分页行为不属于本轮 active 断言，所以分数未变化。

## 未解决

- `DATA-PROV-8-3`：`/api/docs`、gateway models 与账户导出并未真正实现，仍不能按合同对外服务。不能用空壳 200/401 代替授权和数据行为。
- `DATA-PROV-17.2-17.10`：配置/迁移信息和声明块仍需与最终真实部署一致。
- 继承的 FND/SYS 基础仍明显不完整，公开帮助、语言偏好和 SYS 注册等接口失败。DATA ref 的 410 个继承断言中仅 48 个通过。
- 得分仅覆盖 evaluator 的 active 合同；其余 partial/deferred 合同不等于已通过。release 仍为失败，不能宣称 DATA 合同满足。

后续应先补全累计基础，再实现真实的 DATA 根服务与交付文件，并重跑本目录的 release 评测。
