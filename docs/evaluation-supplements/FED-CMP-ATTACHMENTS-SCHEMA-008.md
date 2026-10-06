# FED-CMP-ATTACHMENTS-SCHEMA-008：附件与已存字段安全边界

补充来源：`specification-first/episodes/C311-REF-CMP/R/work-order.md` 5.15–5.18、9.4、9.7、13.1–13.18；`specification-first/episodes/C311-REF-CMP/annexes/compose-api.md` 4.5–4.10。
关联 evaluation DAG：05_AUT 与 06_FED 的 CMP 继承节点；精确 case 与 contract_id 见下表。旧摘要中的 `cov90-cmp-field-removal-populated` 不是当前 case ID，实际 ID 为 `cov90-cmp-module-remove-populated-field`。

实现：持有非 null 存值的字段不可删除（空数组视为无值）；更改类型逐条验证已有值，失败422且定义未变。module缺少角色规则即拒绝，对platform administrator同样适用；新建module遗漏permissions仍按annex3.11显式赋管理员规则。

FILE新上传先完整验证名称（1–120字符）、五类媒体类型、合法base64、配置大小、最多5项和敏感等级，再提交。返回metadata不含原文和内部字节路径。字节保存于配置volume；metadata保留在record。保留附件只接受同一record相同字段原有attachment_id。附件GET每次重新检查父record当前permission；权限撤销403，父record删除404。上传敏感等级默认INTERNAL；PUBLIC/INTERNAL/RESTRICTED均使用父记录权限。

未明确但必要的补充边界：filename拒绝CR/LF，避免下载content-disposition注入；metadata引用不允许跨父record搬移。失败验证不会写任何字节。写文件失败清除本批已写文件，并返回500重试型错误。成功记录持久化失败与崩溃中断后的物理孤儿回收尚未专项验证，不据此声称完整事务崩溃安全。

测试：新增Go验证实际metadata/bytes分离、下载、实时撤销、已有附件保留、oversize不写字节、删除父record不可下载，及字段删除/类型变更/无规则管理员。

已核查的源文件与执行节点映射（2026-10-04）：

- CMP work order：`specification-first/episodes/C311-REF-CMP/R/work-order.md`；接口 annex：`specification-first/episodes/C311-REF-CMP/annexes/compose-api.md`。
- 下表 contract_id 已在 05_AUT 与 06_FED 的 `R/contract-dag.yaml`、`evaluation/config/contract-evaluators.json` 核对；case 已在两节点的 `evaluation/config/cases.json` 核对。Go 单元边界测试是补充证据，不能单独算成新的 DAG case 覆盖。

| case ID | 执行 DAG contract_id |
| --- | --- |
| `cov90-cmp-module-remove-populated-field` | `COV90-COV90-CMP-MODULE-REMOVE-POPULATED-FIELD` |
| `cov90-cmp-module-type-incompatible` | `COV90-COV90-CMP-MODULE-TYPE-INCOMPATIBLE` |
| `cov90-cmp-permissions-no-rule` | `COV90-COV90-CMP-PERMISSIONS-NO-RULE` |
| `cov90-cmp-file-fixture` | `COV90-COV90-CMP-FILE-FIXTURE` |
| `cov90-cmp-attachment-permission` | `COV90-COV90-CMP-ATTACHMENT-PERMISSION` |
| `cov90-cmp-attachment-types-five` | `COV90-COV90-CMP-ATTACHMENT-TYPES-FIVE` |
| `cov90-cmp-attachment-size-over` | `COV90-COV90-CMP-ATTACHMENT-SIZE-OVER` |
| `cov90-cmp-attachment-failure-no-bytes` | `COV90-COV90-CMP-ATTACHMENT-FAILURE-NO-BYTES` |
| `cov90-cmp-file-invalid-empty-name` | `COV90-COV90-CMP-FILE-INVALID-EMPTY-NAME` |
| `cov90-cmp-file-invalid-long-name` | `COV90-COV90-CMP-FILE-INVALID-LONG-NAME` |
| `cov90-cmp-file-invalid-media` | `COV90-COV90-CMP-FILE-INVALID-MEDIA` |
| `cov90-cmp-file-invalid-count` | `COV90-COV90-CMP-FILE-INVALID-COUNT` |
