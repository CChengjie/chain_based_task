# DATA v2 诊断：已废弃

20-case 子集因评测器部署网络配置污染而终止，不能作为产品结果或完整校准。

初始 deployment 的网络来自原 artifact；alternate-listen variant 使用 prepared 网络，产生 `_default` 与 `-default` 漂移。Docker Compose 无法删除仍有数据库连接的原网络；恢复时应用与数据库分处网络。明确的 runtime infrastructure 错误已有日志证据。

- ref: {'PASS': 37, 'NOT_EVALUATED': 1421, 'FAIL': 8, 'SKIPPED': 3, 'ERROR': 1}。结束码 30；保留 summary 与原始断言，仅因评测部署污染废弃。
- B: {'PASS': 37, 'NOT_EVALUATED': 1421, 'FAIL': 8, 'SKIPPED': 3, 'ERROR': 1}。结束码 30；保留 summary 与原始断言，仅因评测部署污染废弃。

本轮 TERM 向内部 single_run 子进程发送，入口完成自有清理并生成 summary。残留的两条备用 owned 网络按精确名称删除，均成功。

最小修复：initial runtime jq 使用 prepared deployment 副本作为输入；保留原 artifact 的静态观察配置。
