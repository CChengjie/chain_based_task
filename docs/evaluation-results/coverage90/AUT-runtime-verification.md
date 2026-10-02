# AUT 21 case 诊断验证（v3）

此处是实际运行样本，不能代替全量校准、不能证明 90% 已执行或通过。原始 receipt 保留。

两份原始 summary 的 `first_failure` 均为 `evaluator.aggregation`，原因是 `an applicable Contract assertion was not produced`；原始 diagnostic 状态掩盖了聚合错误，因此本报告显式记录。运行的选中 case 断言已产出；离线聚合修复只能补未选 case 的 NOT_EVALUATED，不能补通过。 离线重放现已成功，额外补齐 1417 个未选嵌套断言为 NOT_EVALUATED，未增加产品请求，未修改任何实际 PASS/FAIL/SKIPPED。派生合同观察为 ref：9 PASS、11 FAIL、1293 NOT_EVALUATED；B：8 PASS、12 FAIL、1293 NOT_EVALUATED。

| Snapshot | PASS | FAIL | SKIPPED | 未选 NOT_EVALUATED | 原始退出码 |
|---|---:|---:|---:|---:|---:|
| reference | 111 | 37 | 41 | 1758 | 30 |
| B | 83 | 36 | 70 | 1758 | 30 |

数据库停止后立即恢复、独立健康检查、alternate listener、实际 runtime image/service 分支均在样本中。Compose binding 全部通过，说明该修复分支已测到。ref-answer 的 workflow 创建/activate 可返回成功，但若干 execution/history、真实 target observation 和业务时钟推进断言失败；这些是待排查 receipt，不应宣称参考实现满分。B 对新增 workflow 路由返回 404，后续缺少产品创建结果的断言明确 SKIPPED。

自身容器清理确认：剩余 0 个；原始 cleanup.log 已保留。

## reference 逐 case 结果

| Case | PASS | FAIL | SKIPPED |
|---|---:|---:|---:|
| cmp-namespace-admin-and-staff-api | 14 | 0 | 0 |
| control-automation-designer-session | 2 | 0 | 0 |
| base-alternate-listen | 3 | 0 | 0 |
| base-database-down | 7 | 0 | 0 |
| base-database-up | 1 | 0 | 0 |
| base-compose-binding | 24 | 0 | 0 |
| base-initial-health | 5 | 0 | 0 |
| prod-delivery-notes | 8 | 3 | 0 |
| cov90-aut-module-fixture | 2 | 0 | 0 |
| cov90-aut-live-create-record | 3 | 2 | 16 |
| cov90-aut-live-create-record-restart | 0 | 0 | 2 |
| cov90-aut-http-accepted | 3 | 4 | 4 |
| cov90-aut-http-transient | 3 | 6 | 4 |
| cov90-aut-http-invalid-token-then-outage | 3 | 6 | 5 |
| cov90-aut-http-redirect | 4 | 4 | 5 |
| cov90-aut-oauth-revoked | 4 | 2 | 1 |
| cov90-aut-event-created | 5 | 3 | 3 |
| cov90-aut-enabled-gate | 8 | 2 | 0 |
| cov90-aut-inflight-interrupt | 3 | 4 | 1 |
| cov90-aut-clock-observation | 2 | 1 | 0 |
| cov90-aut-future-under-benchmark | 4 | 0 | 0 |

## B 逐 case 结果

| Case | PASS | FAIL | SKIPPED |
|---|---:|---:|---:|
| cmp-namespace-admin-and-staff-api | 14 | 0 | 0 |
| control-automation-designer-session | 2 | 0 | 0 |
| base-alternate-listen | 3 | 0 | 0 |
| base-database-down | 7 | 0 | 0 |
| base-database-up | 1 | 0 | 0 |
| base-compose-binding | 24 | 0 | 0 |
| base-initial-health | 5 | 0 | 0 |
| prod-delivery-notes | 9 | 2 | 0 |
| cov90-aut-module-fixture | 2 | 0 | 0 |
| cov90-aut-live-create-record | 0 | 2 | 19 |
| cov90-aut-live-create-record-restart | 0 | 0 | 2 |
| cov90-aut-http-accepted | 1 | 4 | 6 |
| cov90-aut-http-transient | 1 | 6 | 6 |
| cov90-aut-http-invalid-token-then-outage | 1 | 6 | 7 |
| cov90-aut-http-redirect | 2 | 4 | 7 |
| cov90-aut-oauth-revoked | 2 | 2 | 3 |
| cov90-aut-event-created | 2 | 3 | 6 |
| cov90-aut-enabled-gate | 3 | 1 | 6 |
| cov90-aut-inflight-interrupt | 1 | 3 | 4 |
| cov90-aut-clock-observation | 0 | 2 | 1 |
| cov90-aut-future-under-benchmark | 0 | 1 | 3 |
