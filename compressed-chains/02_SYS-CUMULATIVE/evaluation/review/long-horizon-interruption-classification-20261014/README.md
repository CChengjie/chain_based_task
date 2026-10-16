# 长时评测中断与分类修复

状态：34 项相关测试通过，源码已停止修改，可重新冻结。未启动 Docker 或真实长时评测；未认证任何 Contract。

## 修复与证据

- 双轮包装器取消、异常和防休眠进程启动失败时，终止自建进程组并等待清理。60 秒宽限预算同时约束 leader 和整个组；必要时在随后 10 秒内强制结束。记录 `process_reaped`、`group_exited`、`cleanup_status`，不把进程退出当成 Docker 资源已清理。
- 真实受控 smoke 验证 SIGINT、SIGTERM，以及 parent 先退出但 child 延迟 1 秒清理的情况。后一个场景修复前会提前返回，修复后保留清理标记且进程组已消失。
- 绝对会话提前失效时，记录首个产品失败 ID；依赖它的 keepalive、到期前和到期后观察保留相同失败原因，不会因旧 idle deadline 错报基础设施错误。独立组的真实基础设施错误与真正错过观察窗口仍是 INFRA_ERROR。
- Compose restart 成功但产品 120 秒未恢复健康是 FAIL；控制命令失败仍是 INFRA_ERROR。附件 quick 使用同一个重启函数，分类回归已覆盖。
- 双轮包装器自身加入 `frozen_inputs`；修改该文件会改变冻结快照。包装器总超时与耗时统计使用 monotonic clock。

## 验证

`python3 -m unittest test_two_candidates test_long_horizon test_long_horizon_followup test_long_setup_smoke`

34 项通过，见 `tests-after.log`。修复前证据分别保存在 `tests-before.log`、`restart-tests-before.log`、`freeze-test-before.log` 和 `process-group-before.log`。具体修改与 SHA-256 见 `results.json`。

规范期限保持 900 / 900 / 1800 / 28800 / 3600 秒不变。回归测试中的假时钟仅验证观察器；它不构成任何产品寿命证据。未修改产品、共享 cases/bindings、manifest 或已有证据。
