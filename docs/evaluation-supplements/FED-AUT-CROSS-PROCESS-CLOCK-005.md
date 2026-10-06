# FED-AUT-CROSS-PROCESS-CLOCK-005：跨进程时钟与停止窗口

唯一索引：`FED-AUT-CROSS-PROCESS-CLOCK-005`。

对应 workorder：05_AUT-CUMULATIVE `R/work-order.md` 13.4、13.6、13.9；累计到 06。对应 DAG/case：时钟回退、空 `BENCHMARK_NOW` 启动、AUT inflight/interrupt/restart、SYS 持久化桥接 case。未放宽产品回退保护，也未改 case 的期望。

本机 Python 3.9 的 `time.monotonic()` 在不同解释器进程使用不同起点。runner 在父进程生成 origin、helper 在新进程读当前值，导致实际经过数分钟而观察 elapsed 仍约 0.02 秒；有些新进程读数甚至早于 anchor，从而合法恢复失败。这是夹具基础设施错误，不能算作业务实现不通过。

修复：runner 初始 origin、host-clock 模式转换、后续 helper advance 全部使用同一 `shared_monotonic()`。支持时优先 `clock_gettime(CLOCK_MONOTONIC)`；旧 macOS Python 无此共享时钟能力时明确拒绝运行，不静默退回进程相对起点。时间推进仍然使用 monotonic 差值，不使用 wall-clock 差值。

另一个真实边界：先计算恢复时钟、再停止旧应用时，旧应用在 graceful stop 窗口仍可能持久化更晚的服务端时间。正确顺序是先停止拥有的 application 并等旧进程实际退出，再推进夹具时间，再保留卷重新创建应用。该顺序覆盖 runner 普通恢复、start/restart，以及 SYS 桥接 helper 的 restart/up；其他服务保持原来的操作。

验证：

- 20 个夹具回归通过，含真实不同 Python 解释器间睡眠 0.2 秒后的共享 elapsed、host anchor 后新解释器推进、原非法启动值保持、owned ledger 约束。
- 使用当前产品 `autNow`、`autRecordClockLocked`、`autStartupClockPreflight`，只在临时副本增加独立进程测试：旧进程收到 TERM 后继续写入 4 秒。停止前 advance 导致新进程真实退出 2；旧进程完成停止后再 advance，新进程真实退出 0。
- 可重跑测试：`tools/coverage90/test_compose_clock.py`、`tools/coverage90/test_clock_restart_boundary.py`。产品原目录和 B/ref 没有添加测试探针或改写水位。

实现位置：05/06 各自 `evaluation/run.sh`、`evaluation/runtime/compose_clock.py`，以及 `tools/coverage90/compose_clock.py`。正式 run.sh 全量分数仍需修复后重跑；过去中断证据保留。
