# FED-EVALUATOR-SIGNAL-CLEANUP-004：普通评测中断与进程组清理

唯一索引：`FED-EVALUATOR-SIGNAL-CLEANUP-004`。

范围：05、06 原有 `evaluation/run.sh` 的生命周期控制；没有修改 workorder 的业务要求、case 判断或 B/ref 产品目录。单一 `run.sh` 入口保持一致。

根因：普通 candidate 运行在子 shell 中执行 `single_run`，清理 trap 仅安装在该子 shell。向外层主 shell 的 PID 发送 TERM，会终止父进程但没有把信号传给实际执行和清理进程，造成原始 evidence 没有最终 summary、拥有的 Docker 项目仍运行。此前中断 evidence 保留，不追溯改分。

普通运行与 release 的 B/ref 现在统一使用独立进程组的 wrapper。总体超时默认 7200 秒，可通过 `EVAL_RUN_TIMEOUT` 指定；正常完成保留原返回码。外层 TERM/INT 转发给整个拥有的进程组，退出码分别保留 143/130；超时保留 124。清理有可配置 grace（默认覆盖 City fixture、日志和 Compose teardown 的有界等待），之后强杀仍存活的拥有的子进程；无关进程不受影响，僵尸进程不拖长清理窗口。

子 shell 收到中断，先标记 `evaluator.interrupted`、未完成，再执行原清理和证据汇总。中断 summary 为 `INFRA_ERROR`、`execution_scope=interrupted`、`full_evidence=false`、`release_eligible=false`；正式 score/assertion_score 均为空，已完成断言观察比例单列为 observed_assertion_score。尚未执行的合同保留 NOT_EVALUATED，不计 PASS；清理超过有界 grace 或强杀情况下只能保留已经写出的原始证据，不能保证最终 summary 一定完成。

验证：真实进程回归通过正常 0/7/11/20 返回码、总体超时、TERM/INT 从外层转发、实际 cleanup trap 完成、忽略 TERM 的孙进程被强杀、无关进程存活及僵尸不消耗完整 grace。四组回归约 20 秒。05/06 shell 语法检查通过。产品目录没有改动。
