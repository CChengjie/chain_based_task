# FED-AUT-CONDITION-PROJECTION-001：工作流 test condition 的可扩展返回值

状态：待当前评测完成后应用；不得修改正在运行的 case 快照。

来源：05_AUT-CUMULATIVE/R/work-order.md 5.15 与 14.3。关联 06 累计 DAG 的 AUT-WORKFLOW-CONDITION-SEMANTICS 节点及 aut-workflow-condition-semantics.type-rules 观察点。

适用 case：aut-expanded-condition-{eq,neq,lt,lte,gt,gte,contains,is_set,is_not_set,in}-{true,false}，共 20 个 .truth 断言。

14.3 要求 test 返回 conditions 每项的 position/holds、Boolean would_run；未禁止额外字段。原断言对整个 condition 对象作完全相等比较，因此合法 reason:null 被误判。判断继续使用 Invariant contract，对必需字段 map({position,holds}) 后逐项精确比较，保持原数量、顺序、索引、布尔真值和 would_run。不得只检查包含关系或只取第一项。

补充边界：reason 可省略或为 null；存在非 null reason 时必须为非空 string，无控制字符，且不能包含来源定义的 staff 密码 correct-password。本条只是对可观察文本和已知秘密 canary 的保守检查，不声称证明所有秘密已清理，也不要求 test condition 的 reason 与 execution 的 reason 完全相同。expression-language 5.6 的错误枚举适用于表达式错误，不用它额外限制正常 test 返回的扩展说明。

回归样例必须接受：原必需字段、额外 reason:null、干净 reason string；必须拒绝：错误 holds、错误 position、数量缺失/增加、错误顺序、would_run 字符串、reason 数字/对象/数组、reason 控制字符、reason 暴露 fixture 密码。既有额外未知字段继续允许。

本修补不新增产品覆盖率，也不降低 condition 运算符语义要求。应用后刷新 manifest/baseline fingerprint，再执行 validate-only 和对应 20 个 case；此前运行结果不得替换为新断言产生的结果。
