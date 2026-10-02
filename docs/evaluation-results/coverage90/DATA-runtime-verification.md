# DATA 新增 evaluator 诊断结果

本次用原单入口分别执行 reference 与 B 的 21 个指定 case。它是诊断子集，不能代替全量校准或完整需求通过率。

| 候选 | 记录 PASS | 记录 FAIL | SKIPPED | ERROR | 补齐后的未选 NOT_EVALUATED |
|---|---:|---:|---:|---:|---:|
| ref | 68 | 12 | 24 | 0 | 1869 |
| B | 62 | 18 | 24 | 0 | 1869 |

修复后的备用监听、监听恢复、数据库停机/恢复、随后健康响应、真实 PostgreSQL 身份/卷观察和最终 SIGTERM 均完成。SYS 固定 Python 注册登录 case 实际调用并通过；SMTP 外部观察明确被夹具阻塞。

reference 的失败集中于原生 SYS seed/session 契约与 CLI export/import；B 另有交付说明和 sink 重放断言失败。缺 CSRF capture 的下游测试跳过，未计通过；无法据此宣称 import 与跨重启完整契约通过。

原 v3 最终聚合因漏登记未选 sequence 内断言返回 30，原 CONFIG_ERROR 已保留。独立离线修复补了 459 个未选断言的 NOT_EVALUATED，重新聚合全部合同；真实 PASS、FAIL、SKIPPED 均未改变，任何选中断言缺失都会拒绝重放。所有对外分数保持 null，full_evidence 与 release_eligible 均为 false。

指纹、精确 case 列表、原始 evidence、修复来源、离线指纹差异见同名 JSON 与各 derived summary。运行结束后两次自己的容器、卷、网络均为空。
