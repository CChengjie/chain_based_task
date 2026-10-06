# FED-STARTUP-PROCESS-OBSERVATION-001：启动变体必须观察产品进程

本条补充评测观察方法，不修改产品要求。来源为 `01_FND-CUMULATIVE/R/work-order.md` 4.2–4.7，以及继承 SYS 的无效配置拒绝要求。关联 06 DAG 的 `FND-CONFIGURATION-ERROR-DIAGNOSTIC`、`FND-CONFIGURATION-DIAGNOSTIC-SECRECY`、`COV90-BASE-INVALID-APP_BASE_URL`、`COV90-CORE-INVALID-SESSION_SECRET`、`COV90-CORE-INVALID-SEED-STAFF-PASSWORD`。

诊断 run `20261003162218-85734-1717029893` 中，21 个 JSON 日志断言失败。原始 startup-variant 38/42/46/48 和相应日志实际只有 `unknown flag: --env-file`。这是 Docker Compose `run` 子命令不支持该参数，产品根本未启动；CLI 非零退出先被误判成了产品无效配置拒绝。不得把这种退出当成需求 4.3 的证据，也不能放宽 4.4 的 JSON 日志要求来掩盖它。

runner 现在通过 `run --env KEY=VALUE` 明确传递覆盖值，包括空值；正常 `compose up` 的全局 `--env-file` 保持不变。一次性容器使用本 run/sequence 的唯一名称，退出后保留到 Docker inspect 确认 StartedAt 非空、状态为 exited，并读取真实 ExitCode 后才删除。只有实际产品进程退出才算配置拒绝；CLI/启动基础设施未产生进程时记录 `launch_failed`、基础设施失败和 ERROR。镜像编译失败仍是候选构建失败，不能利用其非零退出使配置拒绝断言 PASS。

实际隔离容器检查使用本轮已构建的候选镜像，分别传入错误 APP_BASE_URL、超范围 HTTP_ADDR、过短 SESSION_SECRET、空 HTTP_METRICS_PASSWORD、空 SEED_STAFF_PASSWORD：全部观察到真实进程 exit 2，stderr 存在命名正确输入的 `{level:error, component:bootstrap, event:config_invalid, input:...}` JSON。另模拟不支持的 Compose 参数：CLI exit 1，未产生容器，按基础设施错误处理。只清理本轮隔离容器及网络，不操作其他评测部署。

独立审查记录位于 `docs/evaluation-results/ref-chain/06-fed-startup-observation-review-20261003/review.json`。这是对观察机制的检查，不是新 release 分数；原诊断结果没有被追溯改成 PASS。后续应按修复后的入口重新执行原 case，保留原 JSON 结构、字段和秘密排除断言。
