# FND 代码质量检验报告

日期：2026-09-23。评测基于 `origin/evaluation` 最新版本与 `origin/main` 合并后的工作树（合并提交 `0c1957d`）。命令：`bash ./run.sh --validate-only`、`bash ./run.sh --release`、ref-answer 的 `go test ./...`、`go test -race ./cmd/app` 和 `go vet ./cmd/app`。

## 结果

| 检查 | 原始运行 | 修复后复测 |
| --- | --- | --- |
| evaluator 配置 | CONFIG_ERROR | PASS |
| Go 测试、竞态和静态检查 | 未作为原始 release 的判据 | PASS |
| release gate | RELEASE_FAIL（40） | PASS（0） |
| B | 23.68/100 | 23.68/100 |
| ref-answer | 97.37/100 | 100.00/100 |
| ref 当前合同断言 | 408/429 | 429/429 |
| ref 全部适用断言（含控制项） | 411/432 | 432/432 |
| ref active 合同 | 36/37 | 37/37 |

原始报告：[第一次 release](evidence/.release-20260923070235-39483-627613057/report.md)；最终报告：[第二次 release](evidence/.release-20260923072149-97276-1527031980/report.md)。各运行目录保留 `summary.json`、`assertions.jsonl`、请求和容器证据。

## 已修复

- evaluator 配置：原分支缺少 `R/work-order.md` 路径；添加指向权威 `specification-first/episodes/C311-REF-FND/R/work-order.md` 的相对链接。内容哈希与 evaluator 清单一致，配置校验通过。
- Work-order 12.14-12.18：无效 `language` 查询值现在回退到会话 cookie，修复 4 个 ES/VI 断言。
- Work-order 12.1-12.13：公开帮助读取数据库保存的 `updated_at` 和 `version`，不再每次生成新时间；修复重启/容器重建后的 16 个快照一致性断言。
- Work-order 8.5-8.7：metrics `path` 标签使用注册路由模式，未知路径统一为 `unmatched`，不暴露调用者动态路径；修复对应断言。新增 Go 回归测试覆盖语言回退和路径标签。

## 范围限定

100/100 表示此 evaluator 的 37 个 active 合同全部通过，不表示 68 个已列合同全部验收。还有 19 个 partial 和 12 个 deferred 合同未按 active 合同执行；后续仍需依照 work-order 扩展测试与实现。
