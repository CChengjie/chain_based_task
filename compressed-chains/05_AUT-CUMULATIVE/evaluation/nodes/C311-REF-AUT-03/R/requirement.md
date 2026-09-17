# C311-REF-AUT-03 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/05_AUT-CUMULATIVE/evaluation/nodes/C311-REF-AUT-03/source-clauses.md`（仅用于定位条款和标注来源缺口）

## 主规范原文摘录

本节点追溯到的条款编号：`10.4.1`、`10.4.2`、`10.4.3`、`13.4.1`、`10.6.1`、`10.6.3`。

> 10.4.1 提醒创建和贪睡过渡如下：
> (a)新的提醒进入SCHEDULED；
> (b) snooze 必须用稍后的时刻替换 due_at ；
> (c) snooze 必须保留历史上之前的到期时间；和
> (d) 暂停必须设置状态 SNOOZED 直到新的到期时间。

> 10.4.2 提醒完成和取消的管理如下：
> (a) 完成和取消是终端转换；和
> (b) 重复任一转换必须是幂等的。

> 10.4.3 在最初的尝试和任何重试中：
> (a) 每个到期的 EMAIL 提醒必须恰好产生一封邮件递送；和
> (b) 每个到期的 IN_APP 提醒必须恰好产生一个可见的通知。

> 13.4.1 预定行为及其呈现方式如下：
> (a) 当运行时提供时，调度行为必须使用 BENCHMARK_NOW；和
> (b) 用户可见的转换遵循 America/New_York。

> 10.6.1 应用程序邮件传送必须立即尝试，然后在可重试失败后一秒和五秒尝试，最多尝试三次。

> 10.6.3 在不确定的响应后重新运行用户操作必须重用传递幂等密钥并导致恰好一条捕获的消息。

## 来源缺口与适用性原文

以下内容逐字保留自节点追溯文件，用于防止把未定义的协议或作者推导扩展成需求：

> | JS runtime, expression library, generic delayed-job engine | PREREQUISITE / NO DIRECT SOURCE CLAUSE | Source specifies outcomes, not engine/language/functions. |

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

