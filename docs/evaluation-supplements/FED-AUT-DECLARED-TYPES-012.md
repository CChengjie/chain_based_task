# FED-AUT-DECLARED-TYPES-012：按声明类型验证，按真实值执行

唯一索引 `FED-AUT-DECLARED-TYPES-012`。补充 `compressed-chains/05_AUT-CUMULATIVE/R/work-order.md` 6.4(b)、6.16(b)、9.3；对应 `specification-first/episodes/C311-REF-AUT/annexes/expression-language.md` 3.2、4.1–4.4、5.4、5.8。

DAG关联：`AUT-EXPRESSION-RUNTIME`、`AUT-ACTION-MODEL`、`COV90-COV90-AUT-REJECT-SET-TYPE`、`COV90-COV90-AUT-CREATE-NULL-RUNTIME`。

表达式类型检查必须从语法和字段声明推导，不能用伪造的代表值运行表达式后把运行失败认作静态非法。例如 `instant(record.text)` 的声明类型为instant；真实text值可能合法也可能非法，字段声明不足以判断其具体日期。静态应允许该表达式赋给DATETIME，运行时非法文本仍必须INVALID_INSTANT。`INTEGER`、`DECIMAL`都映射为表达式number，因此不能因为人为选择1.5代表DECIMAL就把number声明误判不可赋给INTEGER；真实不符合整数约束的结果由执行时Compose验证原子拒绝。

修复：新增只推导声明类型的表达式解析器，覆盖literal/reference/括号/加减和所有限定函数；静态拒绝string→number、boolean→instant、错误函数参数声明类型、错误coalesce类型、非法reference。null继续容许进入运行时验证，函数实际日期格式和真实数值限制由实际表达式运行和记录验证负责。未添加host/network/config能力。

测试包含动态instant、实际非法日期的INVALID_INSTANT、DECLIMAL→number、lower/coalesce/concat/nullable边界、拒绝不兼容类型及unknown/inactive reference。原009中的“代表值推断”说明由本记录替代，009最终正文改写为“模块声明的类型环境”。不以这些类型测试代替完整产品evaluation。
