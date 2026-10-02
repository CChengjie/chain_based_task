# SYS-EVAL-004：审计因果证据与有限攻击探测

来源文件：`specification-first/episodes/C311-REF-SYS/R/work-order.md` 2026.2。

| 唯一索引 | work order / 精确DAG节点 | 补充执行规则 |
| --- | --- | --- |
| SYS-EVAL-004-CAUSAL | 15.1(a,c,d,e,g,h)、15.6 / SYS-WO-15-1-A、SYS-WO-15-1-C、SYS-WO-15-1-D、SYS-WO-15-1-E、SYS-WO-15-1-G、SYS-WO-15-1-H、SYS-WO-15-6 | 实际执行变更，用请求响应X-Request-Id观测adapter与audit correlation关联，比较已知实体ID；不固定规范未枚举的event_type字符串。邮件send和terminal要求两个不同event ID。未观测的撤权、reset变体或integration分支仍是缺口。 |
| SYS-EVAL-004-BODIES | 15.5 / SYS-WO-15-5 | 生成唯一文本/HTML邮件和附件正文标记，检查audit API及CSV均无正文、base64正文和attachment token。有限输入验证不能证明所有序列化方式。 |
| SYS-EVAL-004-IMMUTABILITY | 15.7 / SYS-WO-15-7 | 对集合与常规事件路径尝试PATCH/PUT/DELETE，允许403/404/405，原因分别是拒绝权限、无mutation资源、方法不开放；每次重新读取原有event，必须未改未删。规范未提供mutation API，探测路径不是新增产品接口要求。有限枚举保留partial。 |

这些补充是评测观察程序。它们不会把所有可想象的攻击范围缩成已执行探测，也不通过改动参照产品使case通过。
