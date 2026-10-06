# FED-DATA-CMP-GATEWAY-CLI-002

补充目标：05_AUT-CUMULATIVE/ref-answer 与 06_FED-CUMULATIVE/ref-answer，继承 DATA 与 CMP 的对外契约。本文不改变 work order。

| 来源文件 / 条款 | DAG 与 case | 实现和新增边界 |
| --- | --- | --- |
| specification-first/episodes/C311-REF-DATA/R/work-order.md 8.2(a), 9.3–9.5 | COV90-COV90-DATA-GATEWAY-DENIED-CORRELATION；cov90-data-cors-preflight-118/119、cov90-data-cors-allow-exact、cov90-data-cors-foreign-absent | correlation 在认证之前生成；安全 caller X-Correlation-ID 保留，非法值替换。预检返回204；只允许 APP_BASE_URL 的 scheme+host，拒绝相似域名和 foreign origin，无跨域许可头。 |
| 同文件 8.11–8.15；CMP work-order 18 的文档要求 | COV90-COV90-DATA-DOCS-BEHAVIOR-AGREEMENT、COV90-COV90-CMP-COMPOSE-DOCS | OpenAPI新增真实 gateway models/routes、CMP applications/namespaces 和 accounts/audit-events export；cookie与JWT认证声明。文档仍非全量operation inventory，不宣称全部文档条款完成。 |
| 同文件 15.1–15.7；annexes/export-schemas.md | COV90-COV90-DATA-CLI-EXPORT、COV90-COV90-DATA-CLI-IMPORT-INVALID | main在HTTP启动前识别export/import；export读取同一PG提交状态，并复用脱敏annex投影；import复用HTTP的decode和冲突校验，事务锁定状态行、一次提交并追加domain log。不启动listener，数据库超时20s，失败诊断stderr且非零退出。 |
| specification-first/episodes/C311-REF-CMP/R/work-order.md 4.10；annexes/compose-api.md 2.1；annexes/module-catalogue.md 1.4–1.6 | COV90-COV90-CMP-APPLICATION-NONADMIN-SCOPE | 新增GET /api/compose/applications，固定catalog顺序；当前staff角色仅看app_staff，当前administrator看到两项；实时角色撤销生效；namespace_ids只包含当前enabled关联，排序稳定。 |
| DATA annexes/export-schemas.md accounts rows | DATA export accounts | 投影真实DepartmentCodes与DistrictCodes，保留旧Department fallback；constituent不获得staff范围；不暴露secret。 |

## 验证

05/ref 与 06/ref 的全量 Go 测试通过；另以隔离真实 PostgreSQL 数据库运行两边的 TestDATACLIRealPostgresImportExportAtomic，验证成功导入、重复导入保持 ID、保留原 session、domain log 和成功导出。

两套实现新增测试验证：CORS精确域名/攻击者域名、鉴权失败前correlation、非法correlation替换、bad import在连接数据库前拒绝、export脱敏与真实部门/区域、application实时角色和namespace关联。

## 尚存限制

CLI import的PG事务行锁保证该次修改原子，当前HTTP产品以整行内存缓存写回状态。因此对运行中的服务并发进行CLI import，后续HTTP写可能覆盖其变化。实际使用必须进入停止业务写入的维护窗口，并在导入后重启服务。完全在线并发导入需要重构状态提交策略，不能把当前实现记作该能力通过。CLI export不改状态，可直接读取已提交快照。本文仅记录实测单元回归，不替代完整evaluator的新成绩。
