# RPT-PUBLIC-CONTRACT-002：公开报表接口补充

补充文件：`compressed-chains/07_RPT-CUMULATIVE/R/work-order.md` 第4、5.1–5.2、5.6、8.1–8.2条。对应 DAG `LATE-LATE-RPT-DEFINITION-*`、`LATE-LATE-RPT-REPORT-*`、`LATE-LATE-RPT-CSV-ENCODING`、`LATE-LATE-RPT-EXPORT-AUDIT-SNAPSHOT` 等同名 case 节点。

该文件明确 work order 未规定的路由和字段表示，不替换原有断言。

- `/api/v1/staff/reports`：GET 当前可用 saved definitions；POST 创建。
- `/api/v1/staff/reports/{id}`：GET 原定义及不透明 id、creator_id、shared_roles。
- `/{id}/run`：GET 执行或 POST `{filters:[...]}` 覆盖本次过滤条件；不修改原定义。
- `/{id}/share`：POST `{role}`。仅创建者可共享；当前该 role 成员的可见记录不得超过创建者；无成员的未知 role 不自动获得授权。
- `/{id}/export`：GET 真实 JSON snapshot，固定成员后产生 report_export 审计。
- `/{id}/csv`：GET UTF-8、RFC4180、CRLF CSV，固定成员后产生相同审计。
- `/api/v1/staff/report-builder?entity=accounts|audit-events`：返回 fields、filters、grouping、sorting。

定义为 `{entity,columns:string[],filters:[{field,op,value}],grouping:string[],sort:string[]}`。支持 eq/ne/ge/le/gt/lt；日期值严格 RFC3339。sort 前缀 `-` 表示降序。grouping 使相同字段连续排列，随后执行 sort；相同排序值以稳定 id 打破平局。columns 上限20、grouping上限1、sort上限3；字段必须属于 selected entity。重复输出列未被 work order 禁止，因此合法，CSV按请求顺序保留。

权限使用现有 live session，platform administrator、department manager、supervisor、service agent 或 reports.write 可操作；每次请求重新读取角色和 department/district scope。saved definition 持久在现有事务状态里，creator_id 是现有不透明账户标识。run/items 中的 id 是原始记录标识，并保留所选输出字段。

验证：`go test ./cmd/app -run '^TestRPT'` 检查真实公开创建/查询/执行、21列拒绝不改变状态、匿名拒绝与scope变更。该验证是组件回归，不是完整evaluation成绩。

本补充当前不声明 contact verified-email、七年 retention 或 account deletion 已实现；这些必须由真实产品状态及单独public API实现，不能用 prepared PASS、空结果或静态脚本索引替代。
