# FED-AUT-AUDIT-REQUEST-METADATA-017

状态（2026-10-04）：已窄合并，05/06完整Go测试与配置验证通过；正在重跑受影响case。补丁前完整成绩保留为历史快照，不作为修改后版本分数。

补充来源：`specification-first/episodes/C311-REF-SYS/R/work-order.md` 15.2–15.5（实体、主体、时间、来源、变更前后值、保密），沿累计 AUT 继承；现有 case `cov90-sys-bridge-audit-shape-pagination`，DAG `COV90-COV90-SYS-BRIDGE-AUDIT-SHAPE-PAGINATION`。适用 05 AUT、06 FED ref-answer 和同步后的累计 B。

边界：workflow created/updated 的审计元数据应在实际写入 handler 中绑定当前响应 X-Request-Id、实体 workflow、真实 actor 和 workflow ID，不能在导出或读取时伪造历史关联 ID。变更前后记录非正文定义字段 workflow_id、handle、name、version、active、active_version、trigger_id、trigger_status；HTTP action body 等业务正文不复制到这些行政字段快照。

新增真实 handler 回归 `TestAUTWorkflowAuditCausingRequestAndCommittedState` 验证创建元数据、修改前后 name/version、因果请求 ID 不混用、过期 If-Match 拒绝且不新增审计。测试也验证 action 内容未混入该快照。它是产品边界回归，不单独增加 DAG case 覆盖率或宣称完整字段审计闭包。

局限：该窄修覆盖这两种事件的行政字段；action/condition 等每字段变更的完整前后审计尚需单独需求核查，不把这里只记录行政字段冒充全部定义字段覆盖。
