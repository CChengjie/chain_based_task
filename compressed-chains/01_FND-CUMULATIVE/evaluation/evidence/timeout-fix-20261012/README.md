# 版本探针无限等待修复

原 release 在 B 的默认版本命令停住：B 忽略 `version` 参数并启动服务器；同步 Docker run 没有超时。重启原脚本仍会重现。

现在 default-build、构建 provenance 以及普通 entrypoint/candidate_cli 使用同一个有界执行 helper，默认 15 秒，沿用 EVAL_ENTRYPOINT_TIMEOUT 的 1–600 秒范围。超时退出码为 124，按候选失败处理；容器有固定的评测专属名称，超时、正常结束及外层清理均清除该容器。原 stdout 与终止换行保持。

B、ref-answer、work-order 和 Contract 覆盖状态未修改；仅修改 01 evaluation 的运行逻辑、回归测试及派生哈希绑定。原历史证据保留。停止旧运行是作者操作，其退出结果不作为产品合规性判断。

真实 Docker 回归覆盖正常输出、退出码 7、持续阻塞后的超时与无残留、无效超时配置回退。生产 runner 另运行 B 的三个版本相关 case 与 ref-answer 完整独立评测。结果见 acceptance.json。

## 实际结果

- 配置校验 PASS；真实 Docker 回归 4/4 PASS。
- B 仅选三个版本 case：四个断言均失败，默认版本明确 timeout=true/exit_code=124；不作为完整 B 或 release 得分。
- ref-answer 独立完整评测 PASS，正式及诊断均100；976/976用例断言通过（含运行控制为979/979），27/27 active通过。
- 容器清理成功。旧卡住运行已停止；没有另起全量 release。
