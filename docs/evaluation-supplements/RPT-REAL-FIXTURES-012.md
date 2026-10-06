# RPT-REAL-FIXTURES-012：集成、隐私、权限与浏览器补充

2026-10-05。业务源：`compressed-chains/07_RPT-CUMULATIVE/R/work-order.md`；关联DAG：同节点 `R/contract-dag.yaml`，通过 `evaluation/config/contract-evaluators.json` 连接下述case。不修改Probe判定条件。

`late_rpt_integration_bindings.py` 为 `late-rpt-integration-*` 创建当次独立、真实City Keycloak confidential client，复制已声明的audience/scope配置，通过真实client credentials拿token并实际introspection确认active/client_id/audience/scope。随后公开 `/api/v1/admin/integration-clients` 注册并绑定真实manager账户ID；不用历史records-office client的剩余速率预算冒充fresh client。只有 `integration-rate` 的当次client在准备时从未请求产品export，Probe自己执行60/61。scope IDs来自实际scoped export与真实admin report/audit的不同成员；cursor至少两条实际行；filter用实际VI与非VI账户值及明确updated_since。错误、分页size与顺序断言继续由Probe执行。此helper语法验证完成，真实provider效果仍以正式运行为准。

`late_rpt_extra_bindings.py` 对 `late-rpt-account-delete` 创建独立真实local staff账号、登录、公开创建其CMP record及实际审计。读取完整、有界的审计分页后绑定原record_ids/audit_ids与个人canary；Probe自行确认拒绝未确认删除、真实删除、旧登录不可用、匿名profile与保留引用一致。`late-rpt-server-authority` 使用真实workflow.designer作为无权限角色，真实报告、audit和privacy目标；匿名401、无权403仍分别检验，不以隐藏按钮代替服务端权限。privacy和authority两项真实HTTP原生Probe已PASS；初始运行日志保存在 `evaluation/evidence/repair-regressions/rpt-real-fixtures-004/privacy-authority-native-initial.log`，其中UI首次失败不得算通过。

`late-rpt-report-states` 明确使用浏览器场景允许的隔离响应转换，控制公开report catalogue的delay、200空/非空、422、403、503，真实浏览器观察loading/empty/validation/denied/failed/completed六个不同DOM状态。模拟响应仅用于UI状态，与真实产品数据正确性评分分开，不制造产品PASS收据。

每次prepare最多90秒，单HTTP最多10秒，响应4MiB；privacy audit最多20页/2000项并必须到真实终止页；对private session/provider credential保留私有binding，仅公开HTTP方法、路径、状态与哈希。RPT prepare仍由唯一 `evaluation/run.sh` 调用并按scenario区分，只在必要case创建对应数据。

Contact必须有真实已验证provider身份与live scope/optout分区；retention必须有真实closure生命周期。本文没有伪造这些夹具，未绑定仍如实记录，不算PASS。全量产品评测及清理结果由正式evidence另行报告。

最终使用完全未修改的正式browser adapter重跑六状态原生Probe为PASS，证据 `evaluation/evidence/repair-regressions/rpt-real-fixtures-004/ui-native-final-result.json`。首次失败日志继续保留。

## 可变身份隔离的序列回归

早期诊断发现 `late-rpt-audit-family-identifier_change` 使用seed admin改变login_identifier，导致后续合法seed登录401。这是夹具污染，不能归因于产品本身。已改为通过公开/system/users创建唯一独立local账号并真实登录，只由其自身session/CSRF改变自身标识；seed admin和manager不参与身份变更。真实HTTP序列验证：family PASS → admin原标识登录200且actor不变 → manager原标识登录200 → 再次准备audit并执行shape PASS。证据 `evaluation/evidence/repair-regressions/rpt-real-fixtures-004/identifier-isolation-native-result.json`。
