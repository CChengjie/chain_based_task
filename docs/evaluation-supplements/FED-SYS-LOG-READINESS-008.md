# FED-SYS-LOG-READINESS-008：实际路由日志及子容器退出快检

来源：SYS workorder 2.8、5.3–5.4；FND 累计结构化日志/有界route要求。对应 DAG case SYS-OPS-LOG-REDACTION、SYS-OPS-HTTPS-COOKIE。

公共日志按 Invariant contract 排除秘密、query 和调用者自由路径值。request_completed 日志改用 ServeMux 实际选中的服务器路由 pattern；已匹配动态 /attachments/{id} 不输出真实 ID，未匹配及泛 catch-all 输出 unmatched。保留相关 request_id、实际 status/method、时间与结构字段，不伪造历史日志。

HTTPS fixture 当前 evidence 的 HTTP_ADDR 与 target 都为8080，没有证据支持端口猜测，因此不改部署端口。新增对当前case所创建随机命名子容器的安全状态观察：若 exited/dead，立即报告状态/退出码/OOM，避免在不可恢复的退出状态白等120s；运行中仍保留原完整readiness预算。不读取原始启动日志/secret环境输出，不停止任何非当前case资源。这个诊断没有把failure记为pass，后续实际运行据状态定位真实产品启动问题。

真实HTTP mux regression 验证已匹配动态/未知路径canary都不进入JSON日志，route、相关性和结构字段保持正确。累计Go测试另行报告；readiness只改善失败定位与等待，不能代替HTTPS cookie case结果。
