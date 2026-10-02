# DATA-CMP-EVAL-002：CASE90 扩展的边界与观察规则

唯一索引：`DATA-CMP-EVAL-002`。本文件补充 evaluator 的输入分区、关系观察及夹具要求，不修改产品 workorder。每个子项索引在本文件内唯一。

来源：

- DATA：`specification-first/episodes/C311-REF-DATA/R/work-order.md`，SHA-256 `2cfe4c4c81eb37b13e970ba295ae4fe7d167537135a1b4f62eb6509cd8abcdee`。
- CMP：`specification-first/episodes/C311-REF-CMP/R/work-order.md`，SHA-256 `3f8a6238650ed1ebf36879121e3598c2c13e2c18e97c8de22c631a267c55986c`。
- DATA 的输入/字段形态取 `annexes/integration-boundary.md`；CMP 的形态取 `annexes/compose-api.md`、初始定义取 `annexes/module-catalogue.md`。上述路径均相对 specification-first 对应节点。

完整的 source → DAG Contract → assertion → case 索引：`tools/coverage90/data_cmp/DATA-assertion-index.json` 和 `CMP-assertion-index.json`。每条包含原文、定位点、Contract ID、assertion ID、case ID、matcher 和判断方式。可读清单见 `docs/DATA-CMP-CASE90-DATA.md`、`docs/DATA-CMP-CASE90-CMP.md`。最终 runner/DAG 由主集成步骤维护，生成器只输出可组合 fragment。

| 子索引 | 来源定位点 | DAG / assertion / case 定位 | 规则与期望 | 性质 |
| --- | --- | --- | --- | --- |
| DATA-CMP-EVAL-002-B01 | DATA 4.3–4.5、4.17 | `cov90.data.models.*`；`cov90-data-models-schema`；Contract ID 见机器索引 | 十种实际模型逐个存在；字段携带名称、类型、required/unique 布尔值；类型属于八种规范类型。未要求所有类型都恰好出现在初始模型中。 | 规范分区＋观察形态适配 |
| DATA-CMP-EVAL-002-B02 | DATA 6.7–6.28 | `cov90-data-list-*`、`cov90-data-list-tie-breaker` | 五个 annex 明确列出的列表分别验证；page_size 覆盖 1、100、0、101、负数、文本、小数；错误指针和码严格验证。重复请求比较真实 items；排序 ties 比较真实 identifier。 | 规范边界展开 |
| DATA-CMP-EVAL-002-B03 | DATA 7.1–7.10、14.1–14.10 | `cov90-data-import-*`、`cov90-data-operation-*`、`cov90-data-durability-*` | 接受异步导入为 202；轮询终态后再验证结果/错误；无效第二行不得先存有效第一行；重复文档仅一份账户；改值保持 ID 并推进更新时间。轮询 10 秒是观察预算，未被提升为业务 SLA。 | 关系观察＋执行预算 |
| DATA-CMP-EVAL-002-B04 | DATA 11.1–11.16 | `cov90-data-sink-*` | 按当前时间及原始 bytes 计算签名；合法 whitespace body 仍接受；错误签名不得改变 receipts；重放比较原始 outcome 且仅一份 receipt；缺字段且签名正确的 receipt 保留，不能把签名拒绝记作处理失败 receipt。 | 规范边界展开 |
| DATA-CMP-EVAL-002-B05 | DATA 12.1–12.16 | `cov90-data-oauth-*`、`cov90-data-client-revoke-lifecycle` | expired、wrong_audience、wrong_issuer、invalid_signature、unknown_client、missing_scope 分别用相应 token；缺实际 token fixture 必须 BLOCKED，不准用空 token 或 404 当“负例通过”。撤销后的请求使用撤销前签发且未过期的同一 token。 | 夹具与负例约束 |
| DATA-CMP-EVAL-002-B06 | DATA 13.1–13.16 | `cov90-data-export-*` | account/audit-event 字段集合来自 annex；全体记录 ID 顺序；最终 cursor null；未来时间空集合；非法 instant 拒绝；第一页与后页 ID 有关系。default 页长仅上界检测、snapshot 时间边界仅一部分观察，仍应保留 partial。 | 规范边界＋诚实部分范围 |
| DATA-CMP-EVAL-002-B07 | DATA 9.1–9.21 | `cov90-data-csrf-*`、`cov90-data-cors-*`、`cov90-data-callback-*` | 正确 token 经 X-CSRF-Token 发送；跨 session 与结束后 token 拒绝；正确 Origin 的无 session 登录豁免 CSRF；foreign Origin 无 permissive header。callback 无关联状态不能建立 session。preflight 成功允许 200/204，业务未固定一种空响应形式。 | 规范分区＋合法输出差异 |
| DATA-CMP-EVAL-002-B08 | DATA 9.6–9.9、13.11 | `cov90-data-client-rate-window` | 新鲜完整分钟预算下第 61 次请求 429/RATE_LIMITED；Retry-After 为整数秒；health 不受限。必须先建立 fresh-client-rate-window；已有请求消费过配额时不可把失败强算产品缺陷。 | 独立计数夹具 |
| DATA-CMP-EVAL-002-B09 | DATA 15.1–15.7 | `cov90-data-cli-export`、`cov90-data-cli-import-invalid` | 在已隔离的产品容器调用实际 export/import 子命令；写入 /tmp/cov90-invalid-import.json；无效导入必须非零、stderr 有校验诊断、不打开监听；export stdout 是 JSON 导出。不存在子命令不能用 HTTP 替代通过。 | CLI 观察操作 |
| DATA-CMP-EVAL-002-B10 | CMP 4.1–5.23、6.1–6.14 | `cov90-cmp-namespace-*`、`cov90-cmp-validation-*`、`cov90-cmp-module-*` | slug empty/65/uppercase/underscore/space；INTEGER/DECIMAL/BOOLEAN/DATE/DATETIME/EMAIL/URL 坏值；required、unique、range、SELECT inactive、wrong RECORD/USER reference；拒绝后真实记录数和内容不变。 | 规范边界展开 |
| DATA-CMP-EVAL-002-B11 | CMP 7.3–8.11 | `cov90-cmp-record-*`、`cov90-cmp-revision-immutable` | PATCH 保持 ID/遗漏字段；version 恰好加一；revision 有 before/after 并倒序；缺 If-Match/旧 version/未加引号分别拒绝；原 revisions 和记录保持。immutable/append-only 未暴露 mutation 可为 404 或 405，必须再验证内容没有变。 | 关系判定＋合法拒绝差异 |
| DATA-CMP-EVAL-002-B12 | CMP 9.1–9.11、11.10–11.12、12.9–12.10 | `cov90-cmp-permission-*`、`cov90-cmp-permissions-*`、`cov90-cmp-chart-scoped-creator` | 使用来源目录的 streets.agent 账户；existing session 授权变化立即生效；creator 条件管理员/agent 各创建一条；相应 caller 图表计算 2/1；无 rule 的模块返回 403，不假设必有空列表。 | 真正角色/关系夹具 |
| DATA-CMP-EVAL-002-B13 | CMP 13.1–13.18 | `cov90-cmp-file-*`、`cov90-cmp-attachment-*` | 五种合法 media、三个 sensitivity、五个附件接受/六个拒绝、filename 0/121、非法媒体拒绝、下载 exact bytes；实时撤销 parent 权限后旧 session 禁读。最大尺寸用实际 ATTACHMENT_MAX_BYTES+1，动态 fixture 缺失即 BLOCKED。孤立内部 bytes 的清理未直接观察，仅 metadata 无泄漏部分验证，保持 partial。 | 规范分区＋内部观察限制 |
| DATA-CMP-EVAL-002-B14 | CMP 14.1–14.10 | `cov90-cmp-comment-*` | 真实 comment ID 下 PATCH/DELETE 拒绝，随后仍保留原 body；SHARED/INTERNAL 是分类，在本交付 staff 读取权限相同，不额外发明 resident 可读权限。 | 原规范含义解释 |
| DATA-CMP-EVAL-002-B15 | CMP 15.1–16.10 | `cov90-cmp-custom-*`、`cov90-cmp-category-lifecycle` | 七种补充类型创建/choice order；custom field 投影到 module 和 record；停用保存旧值/历史；type 不得变；category 停用保留原 account 值但新分配失败。 | 规范生命周期展开 |
| DATA-CMP-EVAL-002-B16 | CMP 17.1–18.10 | `cov90-cmp-record-events`、`cov90-cmp-record-failed-no-event`、`cov90-cmp-definition-actual-roundtrip` | 事件有已提交 source record/version；失败写前后 event items 相等。真实 namespace export→新 namespace import→再次 export，比对完整 handles 文档；禁止 record values 和 secret。状态存在性观察不能证明数据库内部事务原子性，仍 partial。 | 跨请求关系验证 |
| DATA-CMP-EVAL-002-B17 | CMP 20.1–20.6 | `cov90-cmp-provisioned-*` | catalogue 唯一且初始模块无记录；修改定义后重启保存 edit；删除后的重启不重新创建；identifier 保持。只有 restart 观察，不声称所有独立 provisioning 启动方式都已检查。 | 生命周期分区 |
| DATA-CMP-EVAL-002-B18 | DATA 16.1–16.6、CMP 18.11 | `cov90-data-docs-*`、`cov90-cmp-compose-docs` | OpenAPI 为当前解析器观察 profile；另一个合法公开格式必须先适配或报 blocked_by_observation，不能强制所有实现采用 OpenAPI。secret 检查比较已知 runtime credential 实值，避免把名为 password 的请求字段当泄密。 | 观察适配约束 |

## 不提升为新增业务要求的事项

所有断言的精确 matcher 与 source refs 以机器索引为准。ASCII 边界样本不擅自决定 Unicode grapheme/码点的未明确语义；命令运行预算不是业务 SLA；字段集合、角色、分类、错误值取原文或 annex，不从 reference 实现反向发明必须满足的细则。`.items`/`.models` 与 `.key`/`.model_key` 是 model registry 观察适配的合法别名，不是新公共 API 要求。

断言存在、fixture 可用、断言被实际执行、断言通过、全部语义闭包，是五件不同的事。集合父节点仅通过真实子断言建立 partial 链接，不把父节点登记当作所有子要求都已通过。源码唯一 DAL/单一 transaction、constant-time HMAC 比较、全部孤立 byte-store 清理等，仍需额外白盒或支持的 fault/存储观察，不能用出现某个单词冒充测试。
