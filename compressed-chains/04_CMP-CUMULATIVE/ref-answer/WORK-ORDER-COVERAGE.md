# CMP Work-order Coverage

逐条以 `specification-first/episodes/C311-REF-CMP/R/work-order.md` 为准；代码注释标明对应条款。这里不把未实现的通用 Compose surface 宣称为 PASS。

| 条款 | 结果 | 证据 |
| --- | --- | --- |
| 1.1-1.4, 2.1-2.25 | PARTIAL | 当前 ref 仍是轻量 Go 适配器，并不等同 work-order 描述的已验收 PostgreSQL/SYS/DATA 基础；继承行为、日志/指标脱敏和统一权限不能判 PASS。 |
| 3.1-3.5 | PARTIAL | `ATTACHMENT_STORE_PATH`/`ATTACHMENT_MAX_BYTES` 在监听前校验，目录创建并试写；其余继承的 active inputs 尚未完整校验。 |
| 3.6 | PASS（配置） | 新增 `customer-system/docker-compose.yml`，`attachment-data` named volume 挂载在 `ATTACHMENT_STORE_PATH`。容器重建后的字节恢复尚未实测。 |
| 4.1-4.13 | PARTIAL | namespace 创建/读取/PATCH/DELETE、slug 唯一和 session/admin gate 已实现；应用关联、完整表示和预置项未完成。 |
| 5.1-5.23 | PARTIAL | module 基础创建/读取/PATCH、handle 去重和版本检查已实现；字段类型变更、数据保全和完整权限规则未完成。 |
| 6.1-6.14 | PARTIAL | 按字段顺序检查 required、基础类型、长度和 SELECT 值；完整范围、唯一性、引用、multi、FILE 校验未完成。 |
| 7.1-7.11 | PARTIAL | 记录创建/列表/单条读取/PATCH/DELETE、namespace 隔离和禁用 namespace 404 已测试；权限范围与事件发布未完成。 |
| 8.1-8.11 | PARTIAL | 记录 revisions、quoted `If-Match`、428/409/版本递增及拒绝后不落库已测试；所有资源的原子持久化与审计仍未完成。 |
| 9.1-9.11 | FAIL | 尚无模块权限规则及 record-level scope；目前只有粗粒度 session/admin gate。 |
| 10.1-10.19 | PARTIAL | 记录列表有确定的 ID 升序与基本 envelope；filter、sort、page token、scope-aware total_count 未完成。 |
| 11.1-11.16 | PARTIAL | pages/navigation 基础路由已建立；页面定义校验、可见性、层级与访问控制未完成。 |
| 12.1-12.13 | PARTIAL | charts 基础存取已建立；报表聚合及当前权限范围计算未完成。 |
| 13.1-13.16 | PARTIAL | 服务请求适配器校验附件数量、文件名、类型和大小；Compose FILE 字段、独立 metadata/bytes/download 授权未完成。 |
| 14.1-14.10 | PARTIAL | comments 有基础创建/读取；标准嵌套路由、父记录授权、visibility/append-only 完整语义未完成。 |
| 15.1-15.14 | PARTIAL | custom-field admin 基础创建/读取已存在；完整定义、PATCH/If-Match 和记录投影未完成。 |
| 16.1-16.10 | PARTIAL | contact categories 返回七个初始 code；权威目录标签、写入、停用和持久化预置未完成。 |
| 17.1-17.6 | FAIL | Compose 记录写入尚未与持久 domain event 原子提交。 |
| 18.1-18.13 | PARTIAL | `/api/compose` 和 export/import 路由存在；目前 export/import 未实现附件要求的文档格式和全量原子验证。 |
| 19.1-19.11 | PARTIAL | YAML block 的键存在，但 active inputs、实际 served roots、`provisioned_modules` 与真实交付仍不一致。 |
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
