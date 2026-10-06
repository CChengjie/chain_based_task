# FED-CMP-CUSTOM-FIELD-AUDIT-033

来源：`specification-first/episodes/C311-REF-SYS/R/work-order.md` 15.2–15.5；累计 CMP custom field 管理。支持既有 `cov90-sys-bridge-audit-shape-pagination` / DAG `COV90-COV90-SYS-BRIDGE-AUDIT-SHAPE-PAGINATION` 与索引031真实浏览器保存行为，不额外计入case覆盖率。

适用公共写入：`POST /api/v1/admin/custom-fields` 创建、`PATCH /api/v1/admin/custom-fields/{field_key}` 修改。真实handler在写入时绑定当前请求correlation、实际actor、entity_type=custom_field与source_channel=api。创建before为空对象、after为实际提交定义；修改before为先前定义、after为提交后定义。安全快照沿已有secret/mail-body/attachment-body排除策略；不在audit reader或export中补造历史元数据。

DELETE不属于该既有接口契约，保持405和无状态变化/无新增审计。本修复不新增删除API。过期If-Match409、不可变type修改422同样不能新增成功变更审计。

真实handler回归开启request ID与DATA CSRF中间件，验证create/update对应请求因果ID、真实actor、来源、标签/version前后值；模拟已持久化的保留credential/body字段，验证两种快照都排除密码、client secret、mail body、attachment body。上述reject/delete边界保持原状态与审计数量。

范围限制：这里只补canonical custom field writer，legacy `/api/v1/custom-fields`等其他writer不在本补丁范围。最终全部audit覆盖须以完整evaluation证据判断。
