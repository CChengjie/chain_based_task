# FED-AUT-TYPED-ACTION-009：工作流赋值类型、路径及错误分类

唯一索引：`FED-AUT-TYPED-ACTION-009`。补充文件：`compressed-chains/05_AUT-CUMULATIVE/R/work-order.md`；累计应用到 05/06 evaluator 及对应产品。

| Work order 定位 | DAG 节点 / case | 判断与期望 |
| --- | --- | --- |
| 6.4(b), 6.8–6.10 | `COV90-COV90-AUT-REJECT-SET-TYPE` | 常量字符串或声明为字符串的源表达式不可赋给INTEGER；HTTP422，`/actions/0/value` INVALID_VALUE，创建数量/原版本/原草稿不变。有效整数及匹配类型表达式应允许。 |
| 8.2(a) | `COV90-COV90-AUT-REJECT-SET-FILE`, `COV90-COV90-AUT-REJECT-SET-MULTI` | SET_FIELD的目标必须单值且非FILE；422，`/actions/0/field` INVALID_VALUE；无部分写入。 |
| 14.13(g), 6.14[INACTIVE_VALUE] | `COV90-COV90-AUT-TEST-FIELD-INACTIVE` | dryrun中的inactive字段为422 INACTIVE_VALUE；unknown/multi/FILE继续INVALID_VALUE，错误路径指向event record字段。此规则仅用于AUT dryrun，不改变CMP通用记录inactive字段忽略规则。 |
| 8.6(c–e), 6.14 | `COV90-COV90-AUT-REJECT-HTTP-PATH-*` | 非origin-local路径含scheme/authority/query/fragment/backslash/dot/parent为422 INVALID_FORMAT；依据后段8.21，更具体地规定1025字符也为422 INVALID_FORMAT；1024上限保持。该项由 FED-AUT-CONTRACT-PRECEDENCE-011 纠正。 |
| 11.3, 11.15(a), 6.14[OUT_OF_RANGE] | `COV90-COV90-AUT-REJECT-SCHEDULE-OUT-OF-RANGE-CODE` | every_seconds=59返回422，`/trigger/schedule/every_seconds` OUT_OF_RANGE；60为合法边界。既有实现上限保持3155760000，超限也OUT_OF_RANGE。 |

表达式类型检查在持锁写入前执行，使用模块声明建立表达式类型环境，按 FED-AUT-DECLARED-TYPES-012 以专用类型解析器推导，不使用代表值运行结果代替声明类型。真实可空值及运行时数据仍由执行时解析和现有记录验证负责，不把静态成功等同于执行成功。

验证：新增真实HTTP创建/PATCH/dryrun测试，拒绝时检查原版本与工作流数量；有效常量、动态整数运算、concat和布尔边界；路径格式与schedule精确错误码。对包含SYS/CMP/DATA/static-condition补丁的临时集成产品运行完整Go测试。未改变历史证据，未把这些单元测试计入完整evaluation分数。
