# 11 条累计链 B/ref-answer 独立运行核查报告

执行日期：2026-09-16。核查原则：每个累计包的 B 和 ref-answer 分别作为独立候选运行；先检查代码/构建，再执行已有 Playwright/API 或统一 adapter。脚本退出码不是唯一依据，逐项 HTTP 结果优先。

## 总矩阵

| 累计链 | B | ref-answer | 代码状态 | 结论 |
|---|---|---|---|---|
| FND | 独立 greenfield 启动 PASS | Playwright/API PASS；adapter 100/100 | 完整 | 可独立运行；B 是空起点，ref 是累计 FND |
| SYS | `go test ./...` PASS；完整 adapter 被 reference-slice 门禁阻断 | `go test ./...` PASS；adapter `100/100` | 完整 | 可独立构建；B 的旧 hash gate 仍要求未随包复制的切片文件 |
| OPS | Playwright 继承项 PASS，增量缺失返回 404 | 7/7 Playwright 场景 PASS | 完整 | 可独立运行；外部真实 fixture 仍未覆盖 |
| CMP | `go test ./...` PASS | `go test ./...` PASS；4/4 Playwright checks PASS（创建返回 201） | 完整 | 可独立运行；创建语义已按 201 校准 |
| DATA | `go test ./...` PASS | `go test ./...` PASS；3/3 Playwright checks PASS（未授权导出 401） | 完整 | 可独立运行；CivicWorks 仅为 adapter 检查 |
| FED | Playwright 运行时 PASS | Playwright 运行时 PASS | staged runtime baseline | 通用联邦能力无直接客户条款 |
| WEB | Playwright 运行时 PASS | Playwright 运行时 PASS | UI_NOT_AVAILABLE | 真实 UI/provider fixture 待补 |
| AUT | 增量路由 404 PASS | 5/5 Playwright PASS | staged adapter | 真实工作流 UI 待补 |
| C311 | 增量路由 404 PASS | 4/4 Playwright PASS | staged adapter | 真实 City311 UI 待补 |
| RPT | 4/4 Playwright PASS | 4/4 Playwright PASS | JSON/CSV adapter | 完整报表数据与 UI 待补 |
| FIN | smoke 404 PASS | smoke 200 PASS | cross-chain smoke adapter | 最终全系统套件仍需扩展 |

## 已运行候选

| 包 | 候选 | 独立检查 | 实际结果 |
|---|---|---|---|
| FND-CUMULATIVE | B | `run-greenfield.sh` + API 404 边界 | startup PASS；`/healthz`、`/api/v1/system/info`=404 |
| FND-CUMULATIVE | ref-answer | `run-unified.sh` + Playwright API | 退出 0；FND-05 adapter `100/100` |
| SYS-CUMULATIVE | B | `go test ./...` + adapter | 构建 PASS；运行时在旧 `reference-slice` preservation gate 阻断 |
| SYS-CUMULATIVE | ref-answer | `go test ./...` + adapter | 构建 PASS；报告 `100/100` |
| OPS-CUMULATIVE | B | Playwright/API | 增量路由 404，继承能力 PASS |
| OPS-CUMULATIVE | ref-answer | Playwright/API | OPS-CUM-01..07 全部 PASS |
| CMP-CUMULATIVE | B/ref | `go test ./...` + Playwright | 两者构建通过；4/4 checks PASS，创建 HTTP 201 |
| DATA-CUMULATIVE | B/ref | `go test ./...` + Playwright | 两者构建通过；3/3 checks PASS，未授权导出 HTTP 401 |

## 判定解释

- `可独立运行` 只表示候选代码能够单独构建/启动，不表示全部需求通过。
- CMP-R-02 已将创建语义校准为 HTTP 201，当前 Playwright 检查通过。
- DATA-R-01 当前未授权导出返回 HTTP 401，当前 Playwright 检查通过。
- 上述链条现已具备可构建的最小累计 B/ref-answer；但其大多是 staged adapter，不能等同完整 Corteza/City311 产品。
- 真实 City311 UI、外部 CivicWorks/邮件/地图 fixture 和 WCAG 浏览器矩阵尚未由这些 staged 包证明。
