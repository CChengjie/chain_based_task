# FED-CMP-OBSERVATION-BINDINGS-018

> 当前状态更新：索引028已实现真实CMP record下载artifact并接入 `late-fed-export-current-scope`；下文原未绑定/阻塞描述及其测试记录属于接口增加前的历史状态。当前边界见 [FED-CMP-RECORD-EXPORT-SCOPE-028.md](FED-CMP-RECORD-EXPORT-SCOPE-028.md)。

补充 `compressed-chains/06_FED-CUMULATIVE/R/work-order.md` 2.3–2.5、4.3–4.7、5.2–5.3 的真实产品观察夹具与边界细则，不添加新的产品功能要求。

| Case | Evaluation DAG 节点 | 判断与预期 |
|---|---|---|
| `late-fed-scope-discovery` | `LATE-LATE-FED-SCOPE-DISCOVERY` | Relational/Exact/Invariant：真实 viewer 创建的记录出现在其列表；真实 admin 创建的另一记录不出现；该 viewer 直接读另一记录得到403且不泄露标记；匿名列表401。真实 list item 的 `record_id` 用配置字段规范化，必须非空且唯一。 |
| `late-fed-attachment-current-permission` | `LATE-LATE-FED-ATTACHMENT-CURRENT-PERMISSION` | Relational/Exact：真实 viewer 在 FILE 字段上传字节，首次下载200且 base64 解码内容与上传字节一致；admin 撤销该独立 module 的 viewer read 后再次读取立即403，返回体不含明文或 base64 字节。 |
| `late-fed-export-current-scope` | `LATE-LATE-FED-EXPORT-CURRENT-SCOPE` | 保持 BLOCKED：尚无已绑定实际 record scope export 接口，不把 record list 充当 export。 |

公有产品接口：`POST /api/v1/session`、`POST /api/compose/namespaces`、`POST …/modules`、`PATCH …/permissions`、`POST/GET …/records`、`GET …/records/{record_id}`、`GET /api/compose/attachments/{attachment_id}`。使用启动输入中的真实种子凭证；admin 与 streets.agent 分别登录，采用产品返回的 opaque session/CSRF。随机 namespace 与两种独立 module 保证权限撤销不会污染 scope case 或旧 case。

观察限制：这两项证明 FED 泛化 record 要求在 CMP 公共接口上的一个观察切片，不证明所有 list/search/feed、所有附件父资源、所有导出路径的语义闭包。scope 使用 CMP creator 条件，不冒称验证部门与 district 条件；后者仍由继承 CMP 对应 case 验证。

夹具生成只记录方法、路径、状态、响应 SHA256 与 `coverage_credit:false`；生成成功不等于 case 通过。最终结果必须来自 probe 实际重新请求产品。绑定文件权限0600，真实 session 仅供评测进程，加入 audit secrecy canaries。缺少产品登录、模块、记录或附件任何前置时保留阻塞原因，不填假结果。

验证：隔离产品真实 HTTP handler（带 request ID 与 DATA CSRF 中间件）运行 scope、attachment、撤销后的 scope 重跑全部通过；未知 record scope export 仍 BLOCKED；重复实际 record_id 拒绝。此测试不是完整节点分数。
