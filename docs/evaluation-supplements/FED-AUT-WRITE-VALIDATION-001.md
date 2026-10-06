# FED-AUT-WRITE-VALIDATION-001：累计 AUT 工作流写入校验补充

唯一索引：`FED-AUT-WRITE-VALIDATION-001`。

补充来源：`compressed-chains/05_AUT-CUMULATIVE/R/work-order.md` 的 4.3、5.11–5.12、6.1–6.4、6.8–6.10、6.13–6.14、8.3–8.6、13 调度条款。对应 06 累计 DAG 继承的 `05_AUT-CUMULATIVE` 合同；定位以相应 case 的 `source_locators` 与 `source.provisions` 为准，不更改原 workorder。

对应 evaluation cases：`aut-expanded-name-too-long`、`aut-expanded-conditions-too-many`、`aut-expanded-actions-empty`、`aut-expanded-actions-too-many`、`aut-expanded-unknown-run-as`、`aut-expanded-record-trigger-missing-scope`、`aut-expanded-record-trigger-unresolvable`、`aut-expanded-expression-forbidden-schedule-record`、`aut-expanded-action-*` 的 action 定义校验、`aut-expanded-http-path-*`、`aut-expanded-schedule-every-*`、`aut-expanded-schedule-both-forms`、`aut-expanded-schedule-no-form`、`aut-expanded-schedule-at-no-offset`、`aut-expanded-schedule-starts-at-no-offset`。

补充边界：

- 写入拒绝不能修改旧工作流的名称、动作、条件、版本。PATCH actions/conditions 是整体替换；JSON 解码不得复用旧切片中的 map 导致残留必填字段或写前修改存储。
- HTTP_CALL 路径按字符数而非 UTF-8 字节计数，最多 1024 字符；裸 `?`、裸 `#`、百分号解码后的反斜线、`.`/`..` 路径段也必须拒绝。同一规则用于写入和执行；无效路径不发起令牌请求或动作请求。
- schedule 最小间隔 60 秒、必须整数；at/starts_at 必须含明确时区。禁止实际 record 引用，但字符串字面量 `"record.private"` 不构成 record 引用。
- 接收人 1 与 10 为合法边界，0 与 11 为拒绝边界；必填 subject/body，HTTP body 必须为对象。
- 记录 action 目标必须存在，values 字段必须存在且有效，必填且无默认值的活动字段不得省略。schedule 不允许 SET_FIELD/ASSIGN。
- 只允许当前 actor 或管理员选择的活动 staff 为 run_as。已经 UNRESOLVABLE 的 trigger 仅修改 enabled 为 false 的例外保持工作单既有规则。

判断方式：写入拒绝及正确错误指针为 Exact / Invariant；拒绝前后定义一致为 Relational；执行路径零外呼为 Invariant。产品级 case 仍通过原 `evaluation/run.sh` 运行。

验证：新增 `aut_write_validation_test.go` 测试 POST/PATCH 拒绝、存储原子性、正常 HTTP/MAIL/CREATE_RECORD、路径字符与编码边界、runtime 零外呼；修正旧 versioning 单测为合法 HTTP_CALL fixture，保留版本/激活/并发断言。临时源码 `go test ./...` 全部通过。

限制：本补丁并未宣称覆盖全部 AUT 静态类型赋值、选项引用和跨工作流调用环路校验；现有 condition 校验保持其范围。上述单元测试结果不等于全量 evaluator 产品通过率，必须重新执行受影响 case 和最终全量评测。
