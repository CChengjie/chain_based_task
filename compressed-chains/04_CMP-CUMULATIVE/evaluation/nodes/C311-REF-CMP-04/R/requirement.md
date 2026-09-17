# C311-REF-CMP-04 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/04_CMP-CUMULATIVE/evaluation/nodes/C311-REF-CMP-04/source-clauses.md`（仅用于定位条款和标注来源缺口）

## 主规范原文摘录

本节点追溯到的条款编号：`7.7.1`、`7.7.3`、`9.4.1`、`9.4.4`、`11.6.2`、`11.6.5`、`13.3.1`、`13.3.2`、`9.7.4`、`9.7.5`、`9.3.4`、`9.3.6`、`9.3.7`、`10.4.1`、`10.4.3`、`7.3.1`、`7.3.3`、`7.3.4`、`7.3.2`、`7.3.5`、`11.5.1`、`11.5.8`、`10.6.1`、`10.6.3`、`7.10.3`。

> 7.7.1 门户、工作人员和 API 提交必须支持第 9 章中的附件合同。

> 7.7.3 当地理编码失败时：
> (a) 应用程序必须保留输入的表单数据；
> (b) 申请必须允许地址更正；和
> (c) 所选服务类型决定是否可以仅使用地址进行提交。

> 9.4.1 附件基数和大小规则如下：
> (a) 请求最多可包含五个附件；和
> (b) 每个附件的大小必须为 10 MiB 或更小。

> 9.4.4 附件访问和外部负载规则如下：
> (a) 附件下载访问权限必须遵循请求查看权限；和
> (b) 当配套合约明确要求时，外部系统有效负载可以包括附件字节。

> 11.6.2 请求正文使用第 9 章模式字段摘要、描述、service_type、请求者、可选位置、可选附件和可选自定义字段。

> 11.6.5 服务请求提交正文使用：
> (a) 包含显示名称和电子邮件以及可选电话的请求者对象；
> (b) 包含地址和可选的纬度和经度的位置对象；
> (c) 包含文件名、media_type 和 content_base64 的附件对象；和
> (d) 由活动自定义字段键键入的 custom_fields 对象。

> 13.3.1 PostgreSQL 数据和上传的附件字节必须使用声明的持久卷。

> 13.3.2 仅重新启动应用程序容器必须保留帐户、请求、草稿、工作流定义、审核条目、文件元数据和集成恢复状态。

> 9.7.4 保留要求如下：
> (a) 服务请求、审计条目和相关历史记录必须自关闭后保留七年；和
> (b) 在基准运行期间，实施必须保留保留元数据并保留这些记录。

> 9.7.5 用户请求的帐户删除必须匿名登录凭据和当前配置文件值，同时通过非识别性逻辑删除保留请求、审核和合法保留引用。

> 9.3.4 关联成分通知行为如下：
> (a) 主要请求者收到提交、状态变更、解决、关闭和重新开放通知；
> (b) 门户可见的AFFECTED_RESIDENT或REPORTER在notify_status=true时收到状态通知；和
> (c) PROPERTY_OWNER 和 ORGANISATION_CONTACT 链接默认禁用通知。

> 9.3.6 提醒包含reminder_id、request_id、title、due_at、timezone、recipient_staff_id、通道 EMAIL 或 IN_APP、状态 SCHEDULED、SNOOZED、COMPLETED 或 CANCELLED 以及完成元数据。

> 9.3.7 每个后续操作必须生成一个仅附加记录，其中包含操作类型、参与者、UTC 时间戳、本地显示时间、请求、可见性和可报告负载。

> 10.4.1 提醒创建和贪睡过渡如下：
> (a)新的提醒进入SCHEDULED；
> (b) snooze 必须用稍后的时刻替换 due_at ；
> (c) snooze 必须保留历史上之前的到期时间；和
> (d) 暂停必须设置状态 SNOOZED 直到新的到期时间。

> 10.4.3 在最初的尝试和任何重试中：
> (a) 每个到期的 EMAIL 提醒必须恰好产生一封邮件递送；和
> (b) 每个到期的 IN_APP 提醒必须恰好产生一个可见的通知。

> 7.3.1 工作流设计者必须能够创建由服务请求创建或状态更改触发的工作流。

> 7.3.3 工作流程定义必须：
> (a) 在影响记录之前明确激活；
> (b) 支持稍后停用；和
> (c) 停用后保留其执行历史记录。

> 7.3.4 每次执行必须记录授权工作流设计者可见的工作流版本、触发器、评估结果、尝试的操作、成功或失败、时间和错误详细信息。

> 7.3.2 工作流程可以：
> (a) 使用字段值和演员角色条件；和
> (b) 执行分配、通知、字段更新或经过身份验证的 HTTP 操作。

> 7.3.5 经过身份验证的 HTTP 工作流程操作必须：
> (a) 使用管理员配置的 OAuth 2.0 客户端凭证连接；和
> (b) 在执行日志中公开响应状态或连接失败。

> 11.5.1 该夹具提供 MAIL_SMTP_HOST、MAIL_SMTP_PORT、MAIL_SMTP_USERNAME、MAIL_SMTP_PASSWORD、MAIL_API_BASE_URL 和 MAIL_API_TOKEN。

> 11.5.8 组合消息附件集可以包含：
> (a) 最多三个附件，每个附件最多为 5 MiB；和
> (b) 仅 image/jpeg、image/png、application/pdf、text/plain 和 application/vnd.openxmlformats-officedocument.wordprocessingml.document 媒体类型。

> 10.6.1 应用程序邮件传送必须立即尝试，然后在可重试失败后一秒和五秒尝试，最多尝试三次。

> 10.6.3 在不确定的响应后重新运行用户操作必须重用传递幂等密钥并导致恰好一条捕获的消息。

> 7.10.3 授权人员必须能够撰写或选择丰富的 HTML 电子邮件模板、预览它、通过提供的邮件装置发送它，并观察传送或终端故障。

## 来源缺口与适用性原文

以下内容逐字保留自节点追溯文件，用于防止把未定义的协议或作者推导扩展成需求：

> | SOURCE GAP | SOURCE GAP | 9.7.5 defines deletion outcomes but not the request/API/UI operation or confirmation workflow; do not invent one. | CMP04-GAP-01 |
> | NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Generic Compose attachments, generic Compose import/export, privacy-request case management, and internal workflow hooks are not specified. City311-specific import/export is covered only where explicit, e.g. 7.4 and 9.8/11.7. | CMP04-AD-01 |

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

