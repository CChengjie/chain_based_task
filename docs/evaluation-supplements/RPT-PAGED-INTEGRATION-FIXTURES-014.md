# RPT-PAGED-INTEGRATION-FIXTURES-014：完整分页与真实登录前置修复

2026-10-05。业务源为 `compressed-chains/07_RPT-CUMULATIVE/R/work-order.md`；对应DAG为同节点 `R/contract-dag.yaml`，关联case仍通过 `evaluation/config/contract-evaluators.json` 对应。

首次完整v18运行（`evaluation/evidence/20261004164320-44377-597026751-candidate`）为3432 PASS /15 FAIL /27 SKIPPED。14个audit FAIL来自执行器以产品默认较小页容量读取20页，未到真实终止游标；集成17项准备错误来自首次manager匿名登录前错误访问尚未建立的credentials['manager']。历史运行不覆盖、不计为修后结果。

| 关联case | 修复与完整性条件 |
| --- | --- |
| `late-rpt-audit-shape`、`late-rpt-audit-admin`、多项 `late-rpt-audit-family-*`、使用full_pagination的audit/export观察 | 首次真实GET若未显式page_size则请求100；将操作path的query与调用filter query解析并安全编码合并，后续游标沿用同一真实query。显式page_size不覆盖。仍要求实际终止游标、ID唯一、最多20页/2000项/60秒；超限FAIL而非截断PASS。 |
| `late-rpt-integration-*` | manager/foreign首次真实登录允许尚未有credential；随后只使用产品实际颁发session/CSRF。缺少任何登录结果仍明确停止准备；不注入认证成功或fallback密码。provider、新client注册和scope判断保持原样。 |
| 缺少credential的晚期Probe调用 | 当本次准备已经失败，报告当前context的真实去敏前置原因；不再把它覆盖为笼统missing credential。仅改缺binding诊断，不改变状态或PASS条件。 |

新增 `evaluation/tools/test_rpt_full_pagination.py` 的三个真实HTTP回归通过：1001项以100页容量在11页真实结束，已有与调用两种query均保留；显式40项页容量仍在20页非终止时FAIL；2001项非终止仍FAIL。安全证据为 `evaluation/evidence/repair-regressions/rpt-real-fixtures-004/page100-public-http-regression.json`。该回归不替代产品完整运行，integration必须在当前部署再次现场验证。

UI browser adapter保持原判定与运行实现；此次分页和准备修复不会把它的历史FAIL改成PASS。
