# RPT-REAL-FIXTURES-004：07 报告真实公开接口夹具

2026-10-04。对应 workorder：`compressed-chains/07_RPT-CUMULATIVE/R/work-order.md`；对应 DAG：同节点 `R/contract-dag.yaml`，定位以 `evaluation/config/contract-evaluators.json` 的 case 映射为准。

本补充明确未在 workorder 枚举的隔离测试方法，不替代业务契约。夹具准备仅描述当前运行实际创建、读取的数据，`coverage_credit:false`；准备成功不算产品断言 PASS。

| Case | 实际夹具与边界 | 判断方式 |
| --- | --- | --- |
| `late-rpt-definition-roundtrip` | 真实 manager 登录并创建含非空列、filter、单一 grouping、排序的 account report；creator_id 取实际接受的报告响应 | Exact + Relational |
| `late-rpt-definition-columns-20/21`、`grouping-1/2`、`sort-3/4` | 用合法 account field 构造20/21列、1/2分组、3/4排序；列界限允许重复合法字段，检验数量上限；拒绝后原列表保持 | Exact + Relational |
| `late-rpt-report-scope` | 当前 manager 创建报告，通过公开 role grant 创建唯一临时窄角色并赋给真实 streets.agent，再 share；scope 分区来自实际 manager/viewer 两次 run 的不同 row IDs | Invariant + Relational |
| `late-rpt-report-filter` | 公开 resident import 创建新真实行，读取新旧 created_at 和 account IDs；分别应用实际日期和 controlled vocabulary 筛选 | Invariant + Relational |
| `late-rpt-report-deterministic` | 同报告重复 run；至少两条真实行，比较成员及次序 | Relational |
| `late-rpt-report-sharing` | 窄角色只授予已确认更窄的 viewer；platform_administrator 作为明确更宽角色；拒绝后定义不变 | Exact + Relational |
| `late-rpt-report-revocation` | 仅撤销本 case 临时角色，不撤销 streets.agent 原 service_agent；下一次真实 run 立即失去报告 grant | Exact / Invariant + Relational |
| `late-rpt-csv-encoding` | 实际 import 的 display_name 同时含逗号、引号和换行；独立 admin report 查询该 email，再输出真实 CSV，预期三列 id/display_name/created_at | Exact + Invariant |
| `late-rpt-export-audit-snapshot` | 当前 manager 的真实 report run 成员作为预期快照；随后 Probe 自己执行 export 并发现新的 report_export 事件 | Relational |
| `late-rpt-report-catalogue` | 当前 viewer 真实 GET 的完整 saved-report ID 列表；仅绑定当次已存在可访问报告 | Exact + Relational |
| `late-rpt-report-builder` | accounts 受支持字段15项，field/filter/grouping/sorting metadata 各自完整比较 | Exact |

执行文件为 `evaluation/runtime/late_rpt_bindings.py`。入口仍为 `evaluation/run.sh`，它将实际 scenario 放入当前运行 context；`provision_late_fed_bindings.py` 对 `late-rpt-*` 使用独立准备分支，避免每项 RPT 都重复部署 FED/CMP 夹具。审计场景委托 `late_rpt_audit_bindings.py`，详见后续审计补充。

管理员、manager、viewer 使用真实 session。创建、授权、导入、POST filter 均使用真实 CSRF 与 Origin。role API 的 Actor 使用真实 `/api/v1/account/profile` 返回的账户 key，而不是随机 session 投影 account ID。匿名 Probe 仍剥离身份凭据，未更改任何判定条件。

每个报告 fixture 总准备预算90秒、每个 HTTP 最多10秒、响应最多4 MiB；身份材料仅写当前一次私有 bindings（0600）。公开准备证据只保留操作、HTTP状态与响应哈希。任何HTTP失败、缺少不同scope/日期行、缺失cookie/CSRF、导入非SUCCEEDED都会明确停止准备；不会生成 PASS 或SQL植入。

此版本尚不绑定 contact、retention、account-delete、integration、UI-state 全部夹具。这些需要额外真实身份验证、生命周期或浏览器前置，不能根据 schema 自行补造可通过结果。正式通过率由后续当前候选全量运行产生，本文的执行器语法检查与fixture描述不构成产品通过率。

## 真实准备修复与原生 Probe 验证（2026-10-05）

已使用当前07产品代码的真实 Go HTTP handler 启动隔离服务器，逐case重新公开准备，并直接运行16项原生报告scenario，16项全部PASS（报告case清单另包含单独浏览器UI case，共17项；该16项原生结果不包含UI case）；证据为 `evaluation/evidence/repair-regressions/rpt-real-fixtures-004/report-native-results.json`。这不等于Docker全量评分。

原seed的manager/viewer STREETS账户都覆盖NORTH，因此没有不同scope成员。现在仅在观察不到不同成员时，通过公开管理员用户创建接口增加真实STREETS/CENTRAL-only staff账户；manager看到它而NORTH viewer看不到，后续断言仍自行请求验证。拒绝把scope为空作为PASS。

CSV输入canary改为真实CRLF字段内部换行，配合Go CSV的CRLF规范化，回读仍必须完整等于输入。撤销临时role的独立管理员控制请求使用一致的真实管理员session/CSRF；报告读取和viewer scope保持独立session。audit明确使用event_id，不再将actor_id误作事件唯一编号。
