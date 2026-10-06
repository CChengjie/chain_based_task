# FED-AUT-CLOCK-MODE-FIXTURE-003：评测启动变体后的业务时钟恢复

唯一索引：`FED-AUT-CLOCK-MODE-FIXTURE-003`。

对应 workorder：05_AUT-CUMULATIVE `R/work-order.md` 13.4、13.6、13.8、13.9；累计到 06_FED-CUMULATIVE。对应 evaluation case：`aut-workflow-startup-inputs`（显式空 `BENCHMARK_NOW` 启动）、`cov90-aut-clock-rollback-startup`、SYS restart/recreate 持久化桥接 case，以及其后的真实登录和 AUT workflow case。

20261004051816 全量运行发现：合法空时钟启动使产品回到真实当前业务时间，但 evaluator 恢复普通部署时仍使用更早的固定时间加运行时长，触发产品正确的时钟回退保护。此轮已中断并保留原始证据，不能用中断运行的 FAIL/SKIPPED 判断新增功能的实际通过率。

修复只涉及 evaluator 拥有的时钟夹具及等待流程，产品高水位和回退拒绝没有放宽：

1. 只有显式 `BENCHMARK_NOW=""`、期望成功且实际 listener/readiness 成功的应用启动变体，才记录一次 host UTC 基线及 monotonic 起点到 runner 私有目录的时钟 ledger。
2. 普通部署恢复使用原固定基线与新 host 基线分别按 monotonic 推进后较晚的值，加原有 2 秒启动余量。过去固定时间能够追上真实时间；未来固定时间也不会因进入真实时间模式而倒退。
3. dedicated startup variant 的显式旧时间（例如 2000 年的非法回退 case）保持原样。夹具不读取或更改产品私有时钟水位，不制造 PASS。
4. Compose `start`/`restart` 保留旧容器环境，不能应用新的 `BENCHMARK_NOW`。只为拥有的 application 改为保留卷的 force-recreate，其他服务仍执行原有操作。原 case 的持久化、身份、内容和重试断言保持不变。
5. HTTP 等待检测到真实 Docker 进程已非零退出（exited/dead/restarting）时立即结束。单纯连接失败、503 或启动中仍使用有界等待，不将它们误判为成功。

文件：05、06 各自 `evaluation/runtime/compose_clock.py` 与 `evaluation/run.sh`，共享可复用逻辑 `tools/coverage90/compose_clock.py`。ledger 是私有 0600 普通文件、原子写入，拒绝符号链接、硬链接和错误服务绑定；模式转换记录在 `evidence/business-clock-observations.jsonl`。

验证：18 个时钟夹具回归通过，包括合法空时钟切换、过去/未来基线、monotonic 起点、所有权、显式非法启动值保持和 application 环境实际更新的操作选择。另用真实 Docker Python 进程非零退出后调用原 runner 的 transport/readiness 等待函数，在配置 120 秒等待时分别约 0.05 秒返回失败；专用容器已移除。还需由正式 `run.sh` 定向验证合法空时钟启动后的正常会话、workflow 创建和实际 HTTP 执行，再执行完整评测。
