# TRACE95-LATE-001：后续节点真实来源恢复与 RPT 通道边界

此索引是观察程序和规范适用性审查，不增加业务要求，不复用旧 PASS。

## TRACE95-LATE-001-R01：生成器保留实际适配器修补

06–11 的 `evaluation/runtime/late/` 与 `tools/coverage90/late/` 曾存在差异。
工具源已同步经过运行的最新实际适配器，包括分页终止检查、身份故障驱动、
退出传播观察、RFC3339 解析、浏览器异步 ready 等待及恢复记录。
重新生成 case 的来源引用不应覆盖这些修补；定义变化后需要新运行证据。

## TRACE95-LATE-001-R02：RPT 来源通道过滤的正反关系

- 来源：`specification-first/episodes/C311-REF-RPT/R/work-order.md`，3.5。
- DAG：`LATE-LATE-RPT-AUDIT-FILTER-SOURCE_CHANNEL`。
- Case：`late-rpt-audit-filter-source_channel`。
- Assertion：`late-rpt-audit-filter-source_channel.outcome`。
- 判断方式：Relational（两次查询同一个真实事件）。
- 前提：通过真实 profile 修改取得不可变的 event ID 和实际 source_channel。
- 期望：按该事件的实际 `api` 通道查询保留该 ID；按互补的 `cli` 通道查询不包含该 ID。
  若事件实际为 cli，则反向执行。无须伪造 cli 审计事件。
- 负向校准：忽略两个请求的 source_channel、始终返回同一事件的实现必须失败。
- 范围：认证一个真实事件在两种合法通道过滤下的关系，不声明所有通道及组合过滤全部认证。

## TRACE95-LATE-001-R03：保留真实不可执行条件

RPT 3.7 只要求对 supplied product 已存在的事件生成审计。07 中尚未引入
City311 的 status transition、assignment、collaborator change、origin-class override
需要独立检查条件适用性，不能伪造请求或事件以计 PASS。
workflow execution、identity link、password reset 是真实已有能力，缺少其因果夹具
应继续明确记为缺少夹具或产品审计缺口。

WEB 3.6 的 Windows、Safari/iOS、Android 等真实系统和客户端要求不能由桌面 Chromium
viewport 模拟替代；缺设备时仍保留原断言和严格分母。支持的规范覆盖、全定位点关联、
全断言 PASS、适用断言 PASS 应并列，不能将结构或未执行的测试转换为 PASS。
