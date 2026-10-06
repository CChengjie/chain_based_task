# FED-AUT-CONTRACT-PRECEDENCE-011：具体契约、现场状态及选中版本

唯一索引：`FED-AUT-CONTRACT-PRECEDENCE-011`。来源：`compressed-chains/05_AUT-CUMULATIVE/R/work-order.md`，以及 `specification-first/episodes/C311-REF-AUT/annexes/expression-language.md`、`annexes/integration-boundary.md`。累计应用05/06。

本记录纠正009中曾把HTTP路径字符上限归为TOO_LONG的判断，009最终正文已改写：8.21是比6.14通用表更具体的要求，任何不满足8.6的path都必须INVALID_FORMAT，包括1025字符。原case精确INVALID_FORMAT恢复，产品也改为此码，上限保持1024。

| 定位 | DAG / case | 必须成立的判断 |
| --- | --- | --- |
| 5.9[name], 6.14 | COV90-COV90-AUT-REJECT-NAME-EMPTY | 已提供的空字符串不是缺少成员；422 `/name` INVALID_VALUE；不写入。缺少name仍REQUIRED。 |
| 8.17(a–b) | COV90-COV90-AUT-REJECT-NON-STRING-EXPRESSION-*，COV90-COV90-AUT-REJECT-CROSS-EXECUTION-EXPRESSION | 非字符串表达式或不合法语法在实际expression指针返回422 INVALID_FORMAT；operator不合法仍INVALID_VALUE；不改成任意非空错误码。 |
| 8.14, 6.8 | COV90-COV90-AUT-REJECT-FORBIDDEN-* | schedule.due/record.deleted不允许SET_FIELD或ASSIGN，422 `/actions/0` INVALID_VALUE。负例动作值使用合法字符串表达式，record删除负例显式依赖模块fixture，避免混入缺模块/表达式格式失败。 |
| 14.13(a,c) | COV90-COV90-AUT-WRONG-CHANGE-KIND、COV90-COV90-AUT-RECORD-EXTRA-MEMBER | 对错误change_kind指向 `/event/change_kind`，额外根成员指向 `/extra`，422 INVALID_VALUE。 |
| expression-language 4.5、5.5 | COV90-COV90-AUT-EXPRESSION-TYPE-NULL | `null EQ null`必须does-not-hold，NULL_VALUE，would_run=false，actions=[]。产品原行为正确；不能将支持null类型解释成null可参与EQ。 |
| integration-boundary7.2、AUT14.15 | COV90-COV90-AUT-WORKFLOW-EVENT-FILTER | 使用明确的 `filter=event_type:eq:schedule.due`，检查真实筛选结果和total_count；旧`event_type="schedule.due"`不是接受的语法。 |
| 4.9、4.16、6.2(b) | COV90-COV90-AUT-UNRESOLVABLE-MODULE | 删除模块后workflow GET/list实时UNRESOLVABLE；sole enabled:true→false更新成功；其他实质更新仍拒绝，不改变原草稿/版本。 |
| 6.17–6.19 | COV90-COV90-AUT-CYCLE-ACTIVATION | 图使用各active_version动作、当前trigger.enabled；旧选中版本enabled=false不能覆盖现场true gate。构成cycle时422 `/actions/0` CONFLICT，activation原子拒绝；live false→true也做同一图检查。 |
| 6.16(b–c)、8.7–8.9 | COV90-COV90-AUT-CREATE-NULL-RUNTIME | 隔离required-target fixture先显式授workflow_designer create/read/update，使NULL失败来自记录验证，不能被无权限前置掩盖；动作FAILED且无记录创建。授权setup本身不计覆盖。 |

验证：真实HTTP测试非字符串表达式、空name、forbidden action、dryrun指针、删除模块实时状态、禁止其他更新及唯一disable例外；真实HTTP selected-version/current-gate激活cycle拒绝且检查版本/active未变化。保留旧证据；完整Go测试及下一轮产品evaluation另行记录，不以单元测试替代evaluation分数。
