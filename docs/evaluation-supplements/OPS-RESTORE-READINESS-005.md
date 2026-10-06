# OPS-RESTORE-READINESS-005

唯一补充索引005。补充 `compressed-chains/10_OPS-CUMULATIVE/R/work-order.md` 的3.11–3.13；关联DAG `LATE-LATE-10_OPS-CUMULATIVE-RESTORE` 与case `late-10_ops-cumulative-restore`。不新增产品响应码、数据模型或客户SLA。

恢复命令成功、Docker发布端口与应用实际就绪是不同观察点。启动期间端口可能先接受连接再关闭，此时Python抛出 `RemoteDisconnected`（属于ConnectionError，不属于URLError）。原轮询只捕获URLError，可能在任何业务读取之前退出，随后7条断言全部SKIPPED；原证据没有阶段计数，因此不能据此认定账户接口或业务状态损坏。

评测仅在独立恢复目标的 `/healthz` 就绪观察中重试暂时连接关闭、连接失败及超时。总轮询预算20秒、单次HTTP超时不超过2秒，记录尝试数、连接错误类别计数、最终HTTP状态与耗时。只有实际HTTP200才能建立就绪前提；预算耗尽保留BLOCKED/SKIPPED。20秒是原100×0.2秒轮询的评测准备预算，不声明为产品SLA。外层进程超时与所有权清理仍生效。

就绪后账户、记录、真实附件、审计、workflow、恢复状态及损坏归档失败检查继续按原Exact/Relational/Invariant条件执行；业务读取不应用该重试规则。HTTP400/401、错误内容、错误数据库状态或失败业务连接不能转为PASS。用例、24条新增断言、3640条全量分母及matcher均保持。

真实HTTP回归主动关闭前两次健康连接，第三次返回200后才比较恢复业务；持续503在预算内结束且不通过；健康就绪后的业务连接关闭仍不能通过。真实备份/恢复与最终累计通过率另以实际产品运行证据确认，回归测试本身不计入产品分数。
