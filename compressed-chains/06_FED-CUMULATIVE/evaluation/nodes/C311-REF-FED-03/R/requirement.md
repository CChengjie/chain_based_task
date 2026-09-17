# C311-REF-FED-03 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/06_FED-CUMULATIVE/evaluation/nodes/C311-REF-FED-03/source-clauses.md`（仅用于定位条款和标注来源缺口）

> 注意：source-clauses 明确标注本节点没有直接的 City311 客户条款。下面的引用仅用于说明被继承或另有归属的要求，不构成本节点新增需求。

## 主规范原文摘录

本节点追溯到的条款编号：`7.9.3`、`7.9.4`、`12.2.2`、`11.2.1`、`11.2.4`、`15.3.1`、`15.3.2`。

> 7.9.3 请求访问历程如下：
> (a) 经过身份验证的选民必须能够查看其链接的请求；和
> (b) 匿名访问者必须能够通过准确的请求编号和提交的电子邮件查找一个请求。

> 7.9.4 状态查找必须显示公共状态和公共历史，包括公共操作、公共时间戳和负责部门。

> 12.2.2 请求队列必须按状态、服务类型、部门、地区、来源类别、来源渠道、受让人、协作者、类别、创建范围和重复组进行过滤。

> 11.2.1 地图服务合约使用：
> (a) MAP_BASE_URL 和 MAP_API_TOKEN 用于服务发现和凭证；和
> (b) UTF-8 JSON 和授权：请求的承载<MAP_API_TOKEN>。

> 11.2.4 映射服务失败表示如下：
> (a) 缺少身份验证返回 401 MAP_UNAUTHENTICATED；和
> (b) 受控中断返回 503 MAP_TEMPORARILY_UNAVAILABLE 和 retryable=true.

> 15.3.1 映射装置必须返回表 15.3.1-A 中的确定性地理编码响应。
> 表 15.3.1-A：确定性地理编码响应
> 输入地址
> 纬度
> 经度
> 100 示例街，布法罗，纽约 14201
> 42.9001
> -78.8801
> 200 示例大道，布法罗，纽约 14202
> 42.9010
> -78.8810
> 300 Sample Road, 布法罗, NY 14203
> 42.8995
> -78.8775

> 15.3.2 映射夹具地址处理：
> (a) 在比较之前修剪外部空白；
> (b) 在比较之前折叠重复的内部空间；
> (c) 比较时不区分大小写；和
> (d) 返回表 15.3.1-A 中所示的规范地址。

## 来源缺口与适用性原文

以下内容逐字保留自节点追溯文件，用于防止把未定义的协议或作者推导扩展成需求：

> | none for generic federation discovery/feed/index | NO DIRECT SOURCE CLAUSE | City311 spec does not require federated discovery resources, peer feeds, or search indexes. |

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

