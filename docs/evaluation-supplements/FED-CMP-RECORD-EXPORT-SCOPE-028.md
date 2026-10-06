# FED-CMP-RECORD-EXPORT-SCOPE-028

补充来源：`compressed-chains/06_FED-CUMULATIVE/R/work-order.md` 2.5、4.7；继承 `specification-first/episodes/C311-REF-CMP/R/work-order.md` 9.1–9.2、9.8、9.11 及 `annexes/compose-api.md` 3.7–3.13 的当前 record permission 语义。FED 未固定新的 record export 入口和文件形状，故在本索引明确下面的公开观察边界。

Case `late-fed-export-current-scope`，DAG `LATE-LATE-FED-EXPORT-CURRENT-SCOPE`。

新增 06 FED 公开接口 `GET /api/compose/namespaces/{namespace_id}/modules/{module_id}/records/export`。它生成并下载独立 JSON artifact，包含 `generated_at`、namespace/module identity、`items` 与真实 `record_id`；响应为 application/json、Content-Disposition attachment，禁止缓存。它不是将已有 record list 换名当成导出：有单次生成时间、完整授权快照、下载边界和真实 export.completed 审计。

生成时在持有状态锁期间读取真实 requester、当前 role/module permission、逐条 record scope，序列化已授权且 active 的 record 字段。采用现有 credentials/body exclusion，密码/token/secret 等保留键及附件正文不进入导出；附件仍可保留 metadata。审计只记录真实actor、module、export kind、row count、生成时间和当前请求关联，不复制 record 正文。

判断方式与预期：

- Invariant：实际下载响应200、有 attachment disposition、JSON类型、合法UTC生成时间；每个实际record_id非空且唯一。
- Relational：用同一真实 viewer 的自建 allowed record 与 admin 的另一 denied record作夹具；导出必须包含前者且排除后者及其内容标记。
- Relational/Exact 回归：同一session中admin撤销read后下一次导出403，重新授予更广范围后重新生成artifact按新范围返回；已经下载的旧snapshot内容不随后续权限修改改变。
- Exact/Invariant 回归：匿名401、constituent403、禁止泄露保护记录与密码/附件字节；每次成功导出的审计关联实际导致请求。

夹具 role 名称 `manager` 绑定到实际 streets.agent 的独立 viewer session，仅是 probe 请求角色标签，不冒称该用户拥有 department_manager role。授权完全由当前 CMP permission 判断。单case随机namespace/module使真实grant/revoke与其他case隔离。

范围限制：此处证明 FED4.7 在新增 CMP record artifact 上的一个可重复观察切片；不认证所有系统export、CSV格式、任意过滤条件或所有部门/district条件闭包。既有 namespace definition export 接口和格式保持其原CMP18契约。06 export作为FED新增接口，不添加到05AUT；06的B仍应由05ref继承，未实现此FED新增接口不能算B旧功能回归。

验证证据：真实公开HTTP的CMP夹具与probe成功执行scope_export；独立handler回归验证权限变化、旧snapshot稳定、实际审计、非授权与凭证/文件正文排除。索引018/025中原scope_export阻塞描述属于新增接口前状态，由本索引的当前实现取代。最终完整节点通过率以完整evaluation证据为准。
