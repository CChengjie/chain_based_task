# Shutdown namespace 独立实验

预定两个场景各运行一次：正常退出与忽略 SIGTERM。两场景的 helper 都与 application 位于同一 Linux 网络命名空间。正常主进程退出后，helper 仍持有该 namespace，直接探测返回 `connection_refused`；忽略 SIGTERM 的服务继续返回 HTTP 200，正确判为没有拒绝新请求。所有自有容器和网络已清理。

**本次 host 发布端口也返回 connection_refused，没有复现历史 read_timeout；没有择优重跑。** 历史 reference 正例的 `read_timeout` 与 0.239 秒进程退出并存，说明 host 端观察不能独立归因产品 listener。不要把 read timeout 当作拒绝。

推荐在 SIGTERM 和数据库锁之前启动 evaluator 自有的网络 namespace helper，并先直接验证正式 `/healthz`。使用相同 helper 在退出后观察原 listener，避免 Docker Desktop published-port 代理；helper 保持 namespace 存活。保留严格 socket 判定、daemon 计时、inflight 守卫和 restart policy。正式实现还应记录 helper 采样时刻；如需最早信号窗口，要预先启动连续采样器，不能重试直到拒绝。

草案只写在 `/tmp/sys_foundation_probe_namespace_draft.py` 和 `/tmp/sys_foundation_namespace_draft.patch`，尚未应用。`py_compile` 与 6 个辅助边界回归通过。完整候选及原正反例须在正式修改后重新校准。
