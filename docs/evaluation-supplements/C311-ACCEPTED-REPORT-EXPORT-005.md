# C311-ACCEPTED-REPORT-EXPORT-005

来源：09 `R/work-order.md` 2.1–2.5、3.2、3.3、3.5；权威附录 `specification-first/episodes/C311-REF-C311/annexes/city311-delivery-contract.md` 1.45、1.89、3.13–3.22。对应DAG：`LATE-LATE-09_C311-CUMULATIVE-ACCEPTED-SURFACES`；case：`late-09_c311-cumulative-accepted-surfaces` 的 report 观察及继承RPT报表case。独立回归不额外计入原case通过率。

实现选择：accepted report-builder/catalogue/run/CSV 引入 `service-requests` 和 `constituents` 实体。请求行读取既有Compose的 city311-domain/service_requests 模块，沿用同一记录ID，当前状态变更会在下一次运行中体现，不复制私有报表库。报表每次执行和导出重新检查当前权限、部门及地区范围。

默认报告列为明确允许的业务字段，不返回请求者邮箱、内部笔记、密码或会话。原有 accounts/audit-events 的字段和行为保留。constituents 使用同一受权限约束的账户投影，只保留 constituent 类型。

City请求和constituents导出复用原有签名bearer校验、crm.export权限、登记客户端实时scope、60请求/分钟、稳定ID分页和续页scope绑定。无scope的遗留登记客户端沿用既有部署范围授权；新登记客户端必须使用真实授权账户。客户端授权改变后旧cursor失效。

显式规格变更：DATA曾只允许accounts和audit-events；City311附录3.14新增constituents、service-requests和follow-up-actions，根据当前workorder1.3，以当前附录为准。原产品单测要求service-requests无条件404，与新增实体冲突，现调整为同一路由必须校验真实签名bearer，匿名返回401且不披露旧请求；另有真实签名、分页和撤权回归覆盖成功路径。没有修改evaluation的继承判据或隐藏冲突失败。follow-up-actions仍是单独列出的未实现范围。

边界回归：`TestC311AcceptedReportReadsComposeAndCurrentScope` 检查真实accepted报告保存、运行、CSV、canonical记录变更、敏感字段排除、实时撤权、匿名401；`TestC311SignedScopedExportKeepsLiveAuthorityAndCursor` 使用真实本地签名issuer/JWKS验证跨部门省略、分页、当前scope变化、旧cursor失效、私有过滤条件422和匿名401。

限制：这些明确字段的观察不能证明所有active custom fields已进入完整表单/报告/导出闭包；follow-up-actions实体、全部City报告及所有业务聚合仍需单独实现和验证。完整附录语义覆盖与现有19项新增断言通过率分别报告。
