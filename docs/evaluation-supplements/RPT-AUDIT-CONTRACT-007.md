# RPT-AUDIT-CONTRACT-007：单事件读取、渠道过滤与匿名引用

补充 `compressed-chains/07_RPT-CUMULATIVE/R/work-order.md` 第2.5、2.10、3.1–3.6与7.4条；对应 `LATE-LATE-RPT-AUDIT-IMMUTABLE`、`LATE-LATE-RPT-AUDIT-FILTER-SOURCE_CHANNEL`、`LATE-LATE-RPT-ACCOUNT-DELETE` 同名case。

`GET /api/v1/staff/audit-events/{event_id}` 读取原事件，event_id继续使用已有不透明且稳定的 `AE-%012d`。访问先认证，再检查audit读取角色和当前department/district scope；匿名401、角色或scope拒绝403，不泄漏foreign event内容。PATCH/DELETE仅返回405，不改写或删除原事件。

现有 `/api/v1/staff/audit-events` 继续使用原有list/filter/pagination引擎，新增 `source_channel` 的string型过滤。支持 `?filter=source_channel:eq:api` 和 `?source_channel=api`；后者翻译成同一typed filter。非matching渠道fixture必须来自实际该渠道public或CLI业务操作，不可修改持久状态伪造。

删除后，若历史event的actor_id或entity_id曾使用现有内部account key/email，则公开投影改为对应已持久的随机tombstone引用；已经是稳定opaque account ID的引用保留。原有audit数组、Object、Actor、timestamp和snapshot均不变；这项读时匿名化保护不修改底层immutable证据。

组件回归 `TestRPTAuditScopedImmutableAndDeletedTombstone` 通过真实单event HTTP读取/拒绝、PATCH/DELETE拒绝、删除account引用投影和原数组不变。完整evaluation成绩另行测量。
