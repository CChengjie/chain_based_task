# FED-CMP-AUDIT-CAUSAL-METADATA-021

来源：`specification-first/episodes/C311-REF-SYS/R/work-order.md` 15.2–15.5；累计 CMP 公共写入。对应既有 case `cov90-sys-bridge-audit-shape-pagination`，DAG `COV90-COV90-SYS-BRIDGE-AUDIT-SHAPE-PAGINATION`，并支持索引018的真实夹具，不额外计入 DAG case 覆盖率。

边界：namespace.created、module.created/deleted、module.permission.changed、record.created/updated/deleted 的审计应由实际 handler 绑定 entity_type、真实 caller actor、当前请求 X-Request-Id 和 source_channel=api，不在 audit reader 或 export 中补造历史事件关联。namespace/module 不使用固定 platform-admin 充当操作人。

创建的 before_values 是空对象，after_values 是实际提交资源安全快照；删除的 before_values 是删除前资源，after_values 是空对象；record 更新保留实际先前快照与提交后快照；permission 更新保持已有对应角色 rule 前后值。快照经过现有 SYS 的 secret/body exclusion，附件只保留其 metadata，不含文件字节。

验证：隔离真实 HTTP 产品 handler（带 DATA CSRF 与 request ID 中间件）完成 namespace/module/permission/record 创建、record 修改删除、module 删除，逐项检查真实actor、entity_type、请求关联、来源和安全快照；已有附件边界回归同时通过。最终全量 evaluator 仍需另行运行。

范围限制：本补丁只修以上已存在事件的真实元数据；不宣称所有其他 CMP definition writer 均已有完备的事件/逐字段审计。
