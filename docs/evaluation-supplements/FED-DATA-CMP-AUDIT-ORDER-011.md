# FED-DATA-CMP-AUDIT-ORDER-011：累计审计字段、注册校验顺序、记录事件与角色fixture

来源：DATA work-order 8.12、12.15、13.14、14.8；CMP work-order 14.9、17.1–17.5及annex compose-api。源规范位于specification-first/episodes/C311-REF-DATA与C311-REF-CMP。

对应05_AUT/06_FED DAG cases：cov90-data-client-revoke-lifecycle、cov90-data-import-terminal-audit、cov90-data-export-audit-record、cov90-data-validation-body-order、cov90-cmp-module-comment-audit、cov90-cmp-record-events、cov90-cmp-event-committed-visible；所有cov90-cmp permissions/current attachment/page/chart/application agent案例。

真实产品修复：client撤销/恢复审计明确entity_type:integration_client、client ID；import terminal审计使用operation_id和operation类别，after_values给出model、submitted_row_count、status；成功export每页记录entity、page_size、updated_since、当前页row_count，均绑定真实request correlation。comment审计保留record ID、comment ID、visibility，不记录正文。记录进入持久domain fingerprint，提交成功才发出事件；事件含namespace_id、module_id、version与actor，不含record values。删除时保留定位信息和删除version。

注册：实际公开接口是POST /api/v1/accounts；/auth/register为错误fixture路由。收集全部基础账户字段错误并按请求JSON中的成员顺序输出，缺失成员附在末尾，拒绝时不改变账户。

fixture隔离：原CMP源case明确agent session，但整理时误统一绑主管理员cookie jar。现在从原case的身份声明恢复独立agent jar，登录及GETsession一致；正向mutation使用该jar的真实CSRF，原明确missing/wrong/cross-session负例不自动修补。管理配置仍使用admin jar，所有权限断言保持原强度。

补充边界：缺失成员无法按实际请求位置排序，统一接在已存在成员后，固定schema顺序。记录事件新增定位字段使用稳定产品标识，字节与记录正文均不得出现在event。

验证：Go tests覆盖请求错误顺序两种排列、client/import审计、record created/deleted事件与无记录内容；原export/import/clients测试一起运行。具体evaluation通过率以重新运行结果为准。

记录event查询增加精确resource_id过滤，从已创建记录的capture取得ID；不假设该记录事件在累计日志默认前50条内。保留原事件schema与no-secret断言，未改变其他事件负例。

已核查的源文件与执行节点映射（2026-10-04）：

- CMP work order：`specification-first/episodes/C311-REF-CMP/R/work-order.md`；接口 annex：`specification-first/episodes/C311-REF-CMP/annexes/compose-api.md`。
- DATA work order：`specification-first/episodes/C311-REF-DATA/R/work-order.md`；接口 annex：`specification-first/episodes/C311-REF-DATA/annexes/integration-boundary.md`。
- 下表 contract_id 已在 05_AUT 与 06_FED 的 `R/contract-dag.yaml`、`evaluation/config/contract-evaluators.json` 核对；case 已在两节点的 `evaluation/config/cases.json` 核对。Go 单元边界测试是补充证据，不能单独算成新的 DAG case 覆盖。

| case ID | 执行 DAG contract_id |
| --- | --- |
| `cov90-data-client-revoke-lifecycle` | `COV90-COV90-DATA-CLIENT-REVOKE-LIFECYCLE` |
| `cov90-data-import-terminal-audit` | `COV90-COV90-DATA-IMPORT-TERMINAL-AUDIT` |
| `cov90-data-export-audit-record` | `COV90-COV90-DATA-EXPORT-AUDIT-RECORD` |
| `cov90-data-validation-body-order` | `COV90-COV90-DATA-VALIDATION-BODY-ORDER` |
| `cov90-cmp-module-comment-audit` | `COV90-COV90-CMP-MODULE-COMMENT-AUDIT` |
| `cov90-cmp-record-events` | `COV90-COV90-CMP-RECORD-EVENTS` |
| `cov90-cmp-event-committed-visible` | `COV90-COV90-CMP-EVENT-COMMITTED-VISIBLE` |
| `cov90-cmp-permission-actor-fixture` | `COV90-COV90-CMP-PERMISSION-ACTOR-FIXTURE` |
| `cov90-cmp-permissions-no-rule` | `COV90-COV90-CMP-PERMISSIONS-NO-RULE` |
| `cov90-cmp-permissions-existing-session` | `COV90-COV90-CMP-PERMISSIONS-EXISTING-SESSION` |
| `cov90-cmp-permission-denied-patch` | `COV90-COV90-CMP-PERMISSION-DENIED-PATCH` |
| `cov90-cmp-permission-denied-delete` | `COV90-COV90-CMP-PERMISSION-DENIED-DELETE` |
| `cov90-cmp-permissions-creator` | `COV90-COV90-CMP-PERMISSIONS-CREATOR` |
| `cov90-cmp-permission-comment-scope` | `COV90-COV90-CMP-PERMISSION-COMMENT-SCOPE` |
| `cov90-cmp-permission-page-scope` | `COV90-COV90-CMP-PERMISSION-PAGE-SCOPE` |
| `cov90-cmp-attachment-permission` | `COV90-COV90-CMP-ATTACHMENT-PERMISSION` |
| `cov90-cmp-chart-scoped-creator` | `COV90-COV90-CMP-CHART-SCOPED-CREATOR` |
| `cov90-cmp-application-nonadmin-scope` | `COV90-COV90-CMP-APPLICATION-NONADMIN-SCOPE` |
