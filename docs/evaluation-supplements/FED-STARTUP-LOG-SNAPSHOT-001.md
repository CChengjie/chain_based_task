# FED-STARTUP-LOG-SNAPSHOT-001：同一启动进程日志可以多次检查

补充评测观察方法，来源为 `01_FND-CUMULATIVE/R/work-order.md` 4.4–4.5，关联 06 DAG 的 `FND-CONFIGURATION-ERROR-DIAGNOSTIC`、`FND-CONFIGURATION-DIAGNOSTIC-SECRECY`、`COV90-BASE-INVALID-APP_BASE_URL`。

诊断 `20261003163429-29170-183052737` 中，log-39 与 log-43 已包含产品进程真实输出的正确 `config_invalid` JSON，结构与字段断言均通过。但 `run_log_scan` 在第一次读完后清空启动日志快照指针，使同一 case 的第二次 log-40/log-44 误读正常应用容器的 `request_completed` 日志，导致 `base.diag-value-app_base_url` 和 `base.diag-value-http_addr` 无法找到所需诊断。这是观察来源错误，不代表产品泄漏无效输入值。

现在保留当前启动变体快照供同一 case、同一 service 的连续 JSON/text 日志检查使用；跨 case 或跨 service 必须重新读对应正常服务日志。既有实际 HTTP 请求会清空启动快照。产品诊断仍必须真实存在，原结构、输入名称与秘密排除谓词不变。不能用前一个 case 的正确诊断替代当前 case 的产品输出。

回归工具 `evaluation/tools/test_variant_log_snapshot.py` 直接执行 runner 的 `run_log_scan`，验证第二次读取与第一次完全相同、输入值保密谓词继续检查、跨 case 不复用、跨 service 不复用。另使用本轮真实 log-39 证据执行相同四项检查，全部通过。此前诊断不追溯计为新 release；仍须重新执行原 case。
