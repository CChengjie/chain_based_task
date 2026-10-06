# FED-SERVICE-CONTROL-READINESS-016 — 受控重启后的就绪等待

状态（2026-10-04）：已窄合并，05/06完整Go测试与配置验证通过；正在重跑受影响case。补丁前完整成绩保留为历史快照，不作为修改后版本分数。

对应workorder：`specification-first/episodes/C311-REF-DATA/R/work-order.md` 7.10（操作状态重启持久化）、10.10（事件日志持久化）；case为cov90-data-durability-restart，DAG节点COV90-COV90-DATA-DURABILITY-RESTART，断言cov90.data.restart.operation.same.364及cov90.data.restart.events.same.365。

完整运行首次重启后操作查询401，但紧接着事件日志查询200；重启前操作查询200。runner的service_control/start、restart仅等待Compose完成，并未等待应用数据库初始化及readiness完成，导致测试观察到启动中的暂态。此处不重新登录、不替换原会话，也不放宽前后操作内容相等关系；统一在受控应用start/restart后等待原wait_ready。该函数保留现有有界启动预算及已退出进程的提前停止逻辑。依赖服务的start/restart和负向SIGTERM观察不加正向readiness等待。

若在预算内仍不就绪，service-control返回失败并记录明确夹具前置失败，不能当作重启或持久化成功。原始401失败证据保留。

验证：提取实际runner的service_control及wait_ready逻辑，真实本地HTTP服务先返回readiness503再200，确认重启控制不会提前返回；另验证就绪失败不能报告控制成功。05与06均通过。完整候选durability重跑是产品持久化验证；此夹具回归本身不增加DAG覆盖或产品分数。

同轮CMP两个受控重启也出现首次读取401：cov90-cmp-provisioned-restart / cov90.cmp.catalogue.same-id.222（DAG COV90-COV90-CMP-PROVISIONED-RESTART），cov90-cmp-provisioned-edit-restart / cov90.cmp.seed.edit.retained.263（DAG COV90-COV90-CMP-PROVISIONED-EDIT-RESTART）。它们使用相同受控重启逻辑，保留稳定ID与管理员修改持久化断言；实际修复效果必须以重跑确认。
