# FED-DATA-CMP-IMPLEMENTATION-001：06 节点继承 DATA/CMP 的实现与验证补充

唯一索引：`FED-DATA-CMP-IMPLEMENTATION-001`。本文件记录既有 workorder 条款对应的产品修补、测试边界与执行证据，不改变 workorder 的验收标准，不把单元测试或定向运行当成完整 evaluation 分数。

## 来源和机器索引

- DATA：`specification-first/episodes/C311-REF-DATA/R/work-order.md`；字段、过滤及排序形式取该节点的 `annexes/integration-boundary.md`。
- CMP：`specification-first/episodes/C311-REF-CMP/R/work-order.md`；请求和表示取 `annexes/compose-api.md`；初始化应用及联系类别取 `annexes/module-catalogue.md`。
- SYS 审计范围：`specification-first/episodes/C311-REF-SYS/R/work-order.md` 7.1、7.7–7.11、15.8–15.16。
- 本轮运行节点：`compressed-chains/06_FED-CUMULATIVE`，DAG 为该节点 `R/contract-dag.yaml`，执行投影为 `evaluation/config/contract-evaluators.json`。
- 逐断言索引：`docs/evaluation-results/ref-chain/fed-data-cmp-implementation-map.json`。包含 95 个相关 case、233 个断言的 case ID、原 workorder 定位点、实际 DAG contract/observable ID、判断方式、matcher 和请求；相关索引并不表示 95 个 case 均已通过。

## 工作项与契约关系

| 子索引 | workorder / annex | 产品文件（相对 06/ref-answer/customer-system/cmd/app） | 实际 DAG / case | 判断和期望 |
| --- | --- | --- | --- | --- |
| B01 | DATA 6.7–6.28；integration-boundary 7.1–7.14 | `data_lists.go`、`data_clients.go`、`data_imports.go`、`data_sink.go` | `COV90-COV90-DATA-LIST-{0,1,2,3}-*` / `cov90-data-list-{0,1,2,3}-*`，逐个完整 ID 见机器索引 | Exact：状态及错误码；Invariant：items、null 最终 cursor、typed filter echo；Relational：重复读取、快照后续页。正常 200；非法 page_size 422；陌生 token 400；错误过滤或排序 422。 |
| B02 | SYS 7.1、7.7–7.11、15.8–15.16；DATA 6.21 | `data_audit_scope.go`、`data_lists.go` | `COV90-COV90-DATA-LIST-0-*`；已有 SYS scope case 需另行全量执行 | Invariant / Relational：管理员部署全域；manager 限其部门；agent/supervisor 必须同时满足部门和 district。缺明确 scope 的历史事件仅允许已获审计权限的自身 actor 查看；明确 out-of-scope 事件即使 actor 为自身也不能绕过范围。下次授权使用当前成员关系，旧 token 不能复用旧权限快照。 |
| B03 | CMP 5.21–5.23、6.1–6.14；compose-api 3.5 | `cmp_validation.go`、`14_cmp_records.go` | `COV90-COV90-CMP-VALIDATION-*` / `cov90-cmp-validation-*` | Exact：422 及字段错误码；Invariant：格式、范围、引用、字段顺序、JSON Pointer；Relational：拒绝请求后 record/revision/audit 不变。unique 验证与提交持同一锁，多次并发重复创建只能提交一份。 |
| B04 | CMP 15.1–15.14；compose-api 6.1–6.6 | `cmp_admin_definitions.go`、`13_cmp_contract.go` | `COV90-COV90-CMP-CUSTOM-*` / `cov90-cmp-custom-*` | Exact / Invariant：创建 201、支持八种类型、完整 schema、labels EN/ES/VI、If-Match/version/type 不可变；Relational：投影字段进入 record values，停用后保留历史值和审计。 |
| B05 | CMP 16.1–16.10；compose-api 6.7–6.9；module-catalogue 7.1–7.2 | `cmp_admin_definitions.go`、`data_imports.go`、`sys_profile.go` | `COV90-COV90-CMP-CATEGORY-LIFECYCLE` / `cov90-cmp-category-lifecycle` | Exact / Invariant：初始七类别按供应顺序、正确 labels、POST/PATCH；Relational：停用保留已有账户值，新导入与新 profile 赋值拒绝停用类别，真实 actor 审计。类别 PATCH 不额外发明 If-Match 要求。 |
| B06 | CMP compose-api 2.2–2.4；module-catalogue 1.4–1.6 | `13_cmp_contract.go`、`cmp_namespace_applications.go` | business fixture 中 `cov90.cmp.namespace.model.6` 关联的 `COV90-COV90-CMP-BUSINESS-FIXTURE` | Invariant：namespace 含 application_ids / created_at / updated_at，省略应用关联时默认 `["app_staff"]`；Exact / Relational：PATCH 支持关联，非法关联不得提交，显式 enabled=false 保留。 |
| B07 | CMP 5.22、6.11–6.12、15.7；既有 custom fixture | `evaluation/config/cases.json` | `COV90-COV90-CMP-CUSTOM-FIXTURE` / `cov90-cmp-custom-fixture` | 原 setup `text:"custom"` 为 6 字符，超过 business schema max_length=5，不能用放宽产品校验让它通过。改为合法 `text:"valid"`，同时保留 `cov90_custom:"historical"` 和所有历史关系断言。这是修正无效夹具，不降低断言。 |

## 可确认的实现选择

1. 数值边界和引用配置键严格采用 `compose-api.md` 3.5 的 `min`、`max`、`ref_module_id`，不加入未经规范确认的别名。
2. DATE 验证有效日历 full-date；DATETIME 验证 RFC 3339 date-time；邮箱必须是 plain address；URL 当前验证非空 scheme/host 的绝对 URL，未把配置项仅 HTTP/HTTPS 的限制擅自加到通用字段。其他 URL scheme 或特殊 URI 的边界尚未由 workorder 明确定义，因此不能把当前实现当成所有合法 URL 的完整证明。
3. 普通列表使用随机快照 cursor 并绑定请求、session 和有效 scope，避免跨 actor、变更过滤或变更成员关系复用。快照保留十分钟、容量 1024 是实现资源预算，不是新增业务 SLA，也未用它判定客户实现必须采用同样数值。
4. FILE 类型仍接收 annex 4.5–4.8 规定的对象数组；格式修补没有把 FILE 错改为字符串，也没有替代独立的文件字节、权限和事务验证。
5. 审计投影现在读取真实事件 metadata 的 entity_type/correlation_id；缺历史 attribution 不伪造。custom/category 新变化提供真实 entity_type。

## 实际测试

隔离候选中完整 `go test ./...` 均通过；下列额外测试亦实际执行：

- `TestDATADeclaredListQueryContract`、`TestDATAListContinuationSnapshotAndCallerBinding`、`TestDATAAuditReadScopeAndNoMutation`：typed Boolean、escaped comma、空集合、严格错误码、快照连续性、token 绑定、审计只读。
- `TestCMPRecordFieldFormatsRangesAndAtomicity`、`TestCMPFieldValidationOrderingReferencesAndEscapedPointer`、`TestCMPRecordUniqueCommitConcurrency`：格式、包容边界、错误顺序和引用；八个并发同值创建只提交一份；unique 并发测试用 race 检查通过。
- `TestCMPCustomDefinitionLifecycle`、`TestCMPContactCategoryAssignmentLifecycle`：admin-only、定义完整、投影入记录、历史保留、类型不可变、旧 version、初始化顺序和停用拒绝；两项 race 检查通过。
- 本轮实际合并后，06 ref-answer 完整 `go test ./...` 通过；`TestDATAAuditRoleDepartmentDistrictScope`、`TestDATAAuditScopeChangeInvalidatesContinuation`、`TestCMPNamespaceApplicationsAndInstants` 亦随之通过。
- `evaluation/run.sh --validate-only` 和修改差异检查通过。配置有效不等于 evaluation 通过。

## 尚不能宣称完整实现的范围

- 完整 06 evaluation 的 95% 产品通过率由本轮完成后的完整 evidence 决定；本文件不提供推算分数。
- CMP record list/detail/create/update/delete 的完整模块及记录权限仍需与 workorder 9.x、2.16–2.19 对齐。仅 `cmpAuthorize(admin=false)` 识别 staff 身份不等于验证具体 CRUD / record scope。
- DATA domain-event log 的 committed event 存储/尾游标原先缺失；是否已由并行 AUT outbox 补齐必须另查完整源与实际 case，不能把 audit 记录直接改名当 domain event。
- SYS supervisor 的“supervised staff”扩展范围及历史 audit 缺失 department/district attribution 尚不能完整证明；当前采用失败关闭，防止未知范围被当成全域权限。
- custom-aware record 列表过滤、类型适配 default 校验与应用、FILE 事务/字节与撤销权限、历史 audit before/after 等仍应以其各自 case 和产品实现核验，不能通过本补充的局部成功宣布全部完成。
