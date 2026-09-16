# 压缩链条验收包

本目录把原 55 个节点压缩为 11 个累计验收对象。原节点文档仍保留在 `behavior-validation-v1/nodes/`，用于条款追踪和增量诊断；压缩包用于累计系统验收。

## 当前状态

| 链条 | 压缩包 | B/ref 代码 | 当前状态 |
|---|---|---|---|
| FND | `01_FND-CUMULATIVE` | 说明入口 | 真实 FND-01..05 仍位于 `benchmark/nodes/`，当前未单独物化累计代码包 |
| SYS | `02_SYS-CUMULATIVE` | 有 | `SYS-CUMULATIVE` 的有序入口 |
| DATA | `03_DATA-CUMULATIVE` | 有 | `DATA-CUMULATIVE` 的有序入口 |
| CMP | `04_CMP-CUMULATIVE` | 有 | `CMP-CUMULATIVE` 的有序入口 |
| AUT | `05_AUT-CUMULATIVE` | 有 | `AUT-CUMULATIVE` 的有序入口 |
| FED | `06_FED-CUMULATIVE` | 有 | `FED-CUMULATIVE` 的有序入口 |
| RPT | `07_RPT-CUMULATIVE` | 有 | `RPT-CUMULATIVE` 的有序入口 |
| WEB | `08_WEB-CUMULATIVE` | 有 | `WEB-CUMULATIVE` 的有序入口 |
| C311 | `09_C311-CUMULATIVE` | 有 | `C311-CUMULATIVE` 的有序入口 |
| OPS | `10_OPS-CUMULATIVE` | 有 | `OPS-CUMULATIVE` 的有序入口 |
| FIN | `11_FIN-CUMULATIVE` | 有 | `FIN-CUMULATIVE` 的有序入口 |

## 物化规则

每个完整压缩包必须包含：累计 `B/`、累计 `ref-answer/`、`evaluation/source-traceability.md`、`evaluation/playwright.md`、`evaluation/check-flow.md`、`evaluation/expected-results.md`、可执行验证脚本及中文报告。没有候选代码时只能建立规范包，不能报告 PASS/FAIL。

## 累计关系

```text
01_FND-CUMULATIVE -> 02_SYS-CUMULATIVE -> 03_DATA-CUMULATIVE -> 04_CMP-CUMULATIVE -> 05_AUT-CUMULATIVE -> 06_FED-CUMULATIVE -> 07_RPT-CUMULATIVE -> 08_WEB-CUMULATIVE -> 09_C311-CUMULATIVE -> 10_OPS-CUMULATIVE -> 11_FIN-CUMULATIVE
```

数字前缀是方案文档中的展示/阅读序号，不改变各包 `provenance.yaml` 中声明的真实依赖关系；该关系是 DAG，不能将目录排序解释成唯一的 B 继承链。原无前缀目录保留为兼容入口。

顺序必须服从权限、数据、认证、状态和集成依赖；不能把不存在的后续代码复制成 ref-answer。

## UI 实现状态

当前已将可直接验收的浏览器界面加入 `AUT-CUMULATIVE`、`CMP-CUMULATIVE`、`C311-CUMULATIVE`、`RPT-CUMULATIVE` 和 `WEB-CUMULATIVE`：这些包的 B/ref-answer 均可启动，页面通过 `page.goto` 操作表单，并对照同包 API 断言结果。其余链条仍以 API/运行时验证为主，不能把 `UI_NOT_AVAILABLE` 当作通过。

这里的轻量 UI 是压缩链条的可运行验收面，不冒充完整 Corteza Vue 产品。若论文要求证明完整 ref-repo 的视觉和响应式一致性，仍需按依赖闭包物化 `client/web`、`lib/vue`、`lib/js`，单独构建 compose/admin/workflow/reporter，并增加真实前端部署矩阵。

所有链条共用的独立外部客户 Mock 已物化在 `external-customer-mock/`。它包含 PostgreSQL、CivicWorks、地图、邮件、身份、工作流、日历和对象存储边界，以及隔离的 reset/fault/snapshot 控制面。映射和启动说明见 `external-customer-mock/README.zh-CN.md` 与 `external-customer-mock/CHAIN-INTEGRATION-MATRIX.zh-CN.md`。FND-GF 可以启动该栈但不要求业务调用；后续链条按矩阵逐步启用。
