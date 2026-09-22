# CMP Work-order Coverage

逐条以 `specification-first/episodes/C311-REF-CMP/R/work-order.md` 为准；代码注释标明对应条款。这里不把未实现的通用 Compose surface 宣称为 PASS。

| 条款 | 结果 | 证据 |
| --- | --- | --- |
| 1.1-1.4, 2.1-2.3, 2.7-2.15, 2.22-2.25 | PARTIAL | 继承 FND/SYS 行为；本次修复保留源码构建、错误脱敏和持久化边界，但尚未实现 work-order 要求的完整 Compose schema。 |
| 2.16-2.21 | PARTIAL | 现有基础角色接口保留；CMP 专用 namespace/module/record scope API 尚未完整提供。 |
| 3.1-3.6 | PASS | `ATTACHMENT_STORE_PATH` 为绝对路径、`ATTACHMENT_MAX_BYTES` 范围校验；启动前创建并写入测试文件；对象卷配置由运行环境提供。 |
| 4.1-4.13, 5.1-5.23, 6.1-6.14 | PARTIAL | 服务请求与自定义字段适配器已存在；完整 namespace/module schema、字段类型和 RFC6901 validation 尚未全部实现。 |
| 7.1-7.11, 8.1-8.11 | PARTIAL | 服务请求 POST/GET、幂等键、持久化、附件前置校验已实现；通用 record revisions/If-Match API 尚未实现。 |
| 9.1-9.11, 10.1-10.21 | PARTIAL | 继承角色基础权限；CMP 专用 record scope、filters、sort/page contract 尚未完整实现。 |
| 11.1-12.13 | PARTIAL | namespace 下的 pages/charts/navigation 路由和持久化定义已提供；完整 module/page/chart validation、reports 与 scope-aware reads 尚未完成。 |
| 13.1-13.16 | PARTIAL | 附件数量、文件名、媒体类型、大小和对象存储调用已校验；独立 attachment metadata/download authorization 尚未完整实现。 |
| 14.1-14.10 | PARTIAL | comments、custom-field admin、contact-category 基础路由已提供并持久化；privacy/reminder/notification 完整语义尚未完成。 |
| 15.1-15.11 | PARTIAL | `/api/compose`、namespace export/import 基础 envelope 已提供；完整 REST schema、全量导入验证和 generated API description 尚未完成。 |
| 19.1-19.11 | PASS | `DELIVERY-NOTES.md` 现在包含 work-order 要求的唯一 YAML block、`served_roots`、`provisioned_modules` 和证据。 |

## 验证

```text
(cd ref-answer/customer-system && go test ./...)
node evaluation/run-external-integration.mjs
node --check evaluation/run-playwright.mjs
```

外部对象存储集成已通过：请求附件先完成校验，再以 `Authorization` 与 `X-Benchmark-Run-Id` 调用 mock object store；失败不会写入本地请求映射。
