# AUT Work-order Coverage

AUT `B/customer-system/` and `ref-answer/customer-system/` were first synchronized from the CMP `ref-answer` baseline. AUT changes are limited to the automation startup contract, event catalog, workflow representation, admin lifecycle endpoints, and delivery metadata.

## AUT Coverage

| 条款 | 结果 | 证据 |
| --- | --- | --- |
| 1.1-1.3, 2.1-2.27 | PARTIAL | CMP/FND/SYS/DATA behavior is inherited; complete automation event durability and execution semantics remain outside the active runner. |
| 3.1-3.6 | PASS (active runner) | `cmd/app/12_aut.go` validates all required workflow inputs before listening; unreachable target does not block health. |
| 4.1-4.16 | PARTIAL | Event catalog and trigger fields are represented; post-commit event authority snapshots and unresolvable-trigger persistence remain incomplete. |
| 5.1-5.21, 6.1-6.19 | PARTIAL | Workflow definition validation and ordered conditions/actions are exposed; complete expression/action graph validation remains incomplete. |
| 7.1-7.18 | PASS (active runner) | Workflow CRUD, optimistic version increment, activation/deactivation and persistent representation are exercised by AUT lifecycle cases. |
| 8.1-12.22 | PARTIAL | Action declarations, execution listing and OAuth configuration are present; full scheduler, retries, execution frames and side-effect semantics remain incomplete. |
| 13.1-13.9 | PASS (startup) | `BENCHMARK_NOW` is validated and used by automation clock helpers. |
| 14.1-14.24 | PASS (active runner) | Automation root, event catalog, admin workflow lifecycle and listing validation are exercised. |
| 15.1-15.3 | PASS | Clean startup does not provision workflows or triggers. |
| 16.1-16.11 | PASS (static) | `DELIVERY-NOTES.md` lists AUT inputs, served root, five action kinds, test command and provision traceability. |
| 17.1-17.11 | UNVERIFIED | Full City target, scheduler restart, database recovery and external service scenarios require supplied integration fixtures. |

## Validation

`bash evaluation/run.sh --validate-only` passes. `go test ./...` passes for both AUT B and ref-answer. The latest release report is retained under `evaluation/evidence/`; the runner currently executes 49 active contracts (41 partial and 480 deferred), so release PASS is limited to executable coverage and does not claim the full work-order is complete.

逐条以 `specification-first/episodes/C311-REF-CMP/R/work-order.md` 为准；代码注释标明对应条款。这里不把未实现的通用 Compose surface 宣称为 PASS。

## 继承与测评范围

`04_CMP-CUMULATIVE/B/` 已与 `03_DATA-CUMULATIVE/ref-answer/` 按目录同步（排除 `.DS_Store` 和未跟踪 `provenance.yaml`）；`diff -qr` 无差异。CMP ref-answer 以同一 DATA 源码为基础，叠加 CMP 附件配置、Compose 路由、状态与测试。DATA 的 PostgreSQL、身份、导入导出和签名 sink 实现没有被旧 CMP 轻量基线替换。

当前分支引入 `origin/evaluation` 的 CMP v6 合同 runner 和 `R/contract-dag.yaml`，继承 DATA 的 City 邮件/身份夹具启动与完整环境传递，并修正 CMP realm 的 records-office 客户端密钥。CMP 夹具改用提供的 seed 密码登录后再授权；类别目录使用管理员会话；CMP 已开放的 `/api/compose` 不再被 DATA 阶段的“未服务 root”断言要求返回 404。以上是启动与跨节点合同适配，未放宽 CMP 功能断言。

| 条款 | 结果 | 证据 |
| --- | --- | --- |
| 1.1-1.4, 2.1-2.25 | PARTIAL | 已精确继承 DATA ref-answer 源码并通过本轮 CMP 继承断言；但 DATA 本身仍有未完成的通用事务、网关、事件及安全条款，不能将全套继续规则判 PASS。匿名访问未匹配的 admin/staff 路径现在返回 401；已认证但未实现的操作仍返回 404。 |
| 3.1-3.5 | PARTIAL | `ATTACHMENT_STORE_PATH`/`ATTACHMENT_MAX_BYTES` 在监听前校验，目录创建并试写；其余继承的 active inputs 尚未完整校验。 |
| 3.6 | PASS（配置） | 新增 `customer-system/docker-compose.yml`，`attachment-data` named volume 挂载在 `ATTACHMENT_STORE_PATH`。容器重建后的字节恢复尚未实测。 |
| 4.1-4.13 | PARTIAL | namespace 创建/读取/PATCH/DELETE、slug 唯一和 session/admin gate 已实现；应用关联、完整表示和预置项未完成。 |
| 5.1-5.23 | PARTIAL | module 创建/读取/PATCH、时间元数据、handle 去重、字段 handle 唯一、版本检查和空模块 DELETE 已测试；字段类型变更、数据保全和完整权限规则未完成。 |
| 6.1-6.14 | PARTIAL | 按字段顺序检查 required、基础类型、长度和 SELECT 值；完整范围、唯一性、引用、multi、FILE 校验未完成。 |
| 7.1-7.11 | PARTIAL | 记录创建/列表/单条读取/PATCH/DELETE、namespace 隔离和禁用 namespace 404 已测试；权限范围与事件发布未完成。 |
| 8.1-8.11 | PARTIAL | 记录 revisions、quoted `If-Match`、428/409/版本递增及拒绝后不落库已测试；所有资源的原子持久化与审计仍未完成。 |
| 9.1-9.11 | FAIL | 尚无模块权限规则及 record-level scope；管理员定义路由和评论父记录现有 401/403 保护，但不能替代规定的模块权限模型。 |
| 10.1-10.19 | PARTIAL | 记录列表有确定的 ID 升序与基本 envelope；filter、sort、page token、scope-aware total_count 未完成。 |
| 11.1-11.16 | PARTIAL | pages/navigation 基础路由已建立；页面定义校验、可见性、层级与访问控制未完成。 |
| 12.1-12.13 | PARTIAL | charts 基础存取已建立；报表聚合及当前权限范围计算未完成。 |
| 13.1-13.16 | PARTIAL | 服务请求适配器校验附件数量、文件名、类型和大小；Compose FILE 字段、独立 metadata/bytes/download 授权未完成。 |
| 14.1-14.10 | PARTIAL | comments 使用嵌套父记录路由，并核查 namespace/module/record 与当前 actor；仅创建者或管理员可访问。完整模块权限规则、visibility 和 append-only 语义仍未完成。 |
| 15.1-15.14 | PARTIAL | custom-field admin 基础创建/读取已存在；完整定义、PATCH/If-Match 和记录投影未完成。 |
| 16.1-16.10 | PARTIAL | contact categories 返回七个初始 code；权威目录标签、写入、停用和持久化预置未完成。 |
| 17.1-17.6 | FAIL | Compose 记录写入尚未与持久 domain event 原子提交。 |
| 18.1-18.13 | PARTIAL | `/api/compose` 和 export/import 路由存在；目前 export/import 未实现附件要求的文档格式和全量原子验证。 |
| 19.1-19.11 | PARTIAL | `DELIVERY-NOTES.md` 改为 CMP runtime 命令，列出附件输入和 Compose root，并如实标明 `provisioned_modules: []`；完整 active-input/served-root 清单及证据关系仍需核查。 |
| 20.1-20.6 | FAIL | 尚未按 `module-catalogue.md` 预置 namespace/modules/pages/charts/permissions，也未验证重启及删除后行为。 |
| 21.1-21.10 | UNVERIFIED | Compose 配置静态展开通过；尚未运行完整 City services + PostgreSQL 恢复和容器重建验收。 |

## 验证

```text
(cd ref-answer/customer-system && go test ./...)
node evaluation/run-external-integration.mjs
node --check evaluation/run-playwright.mjs
```

外部对象存储集成已通过：请求附件先完成校验，再以 `Authorization` 与 `X-Benchmark-Run-Id` 调用 mock object store；失败不会写入本地请求映射。

本轮增加 `go test ./cmd/app -race`：验证未登录 401、跨 namespace 404、disabled namespace 404、短字段拒绝后不落库、记录 428/409、修订版本、PATCH 保留属性及 namespace/module 版本冲突。

注意：旧覆盖表将 work-order 第 14/15/16/18 节错配，现已按实际章节重排；存在的路由并不等于该节 PASS。

本轮验证：CMP B 与 CMP ref-answer 均通过 `go test ./...`，ref-answer 也通过新增的联合路由注册、持久化、管理员/评论鉴权、模块元数据/字段唯一性/删除及匿名保护边界单测。`bash evaluation/run.sh --validate-only` 通过。最终 `bash evaluation/run.sh --release` 报告为 `evaluation/evidence/.release-20260924094904-30341-102462447/report.md`，release gate 为 **PASS**，snapshot contrast 为 **SATISFIED**：B 继承 443/443、CMP 当前 14/154；ref-answer 继承 443/443、CMP 当前 154/154，weighted 100/100。这里的 PASS 仅覆盖 runner 当前 active 的 47/527 个合同（另有 28 partial、452 deferred）；不是全部 CMP work-order 的验收。原始 evidence 保留本地，未提交。
