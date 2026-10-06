# FED-POSITIVE-VARIANT-CLOCK-008：正向启动变体保留业务时钟连续性

- 索引：FED-POSITIVE-VARIANT-CLOCK-008（唯一）。
- 对应 workorder：`compressed-chains/01_FND-CUMULATIVE/R/work-order.md` 1.6、3.8、4.1[HTTP_ADDR]；`compressed-chains/05_AUT-CUMULATIVE/R/work-order.md` 13.4、13.6、13.8、13.9、17.8（06 累计继承）。该说明补充评测夹具的执行顺序，不增加产品业务约束。
- 对应 evaluation：05_AUT、06_FED 的 `base-alternate-listen` 与正向 `startup_variant`；DAG 节点 `FND-LISTEN-ADDRESS`、`FND-STARTUP-CONFIGURATION`、`AUT-BUSINESS-CLOCK`、`COV90-COV90-AUT-CLOCK-ROLLBACK-STARTUP`。

## 问题与期望

改变 HTTP_ADDR 时，评测器从原始 Compose 重新构造变体。原始文件含最初的固定业务时间，而持续运行的应用已持久化了更晚时间。直接启动该变体会被正确实现的服务器拒绝，产生 `config_invalid BENCHMARK_NOW`，并阻断后续测试。

预期：评测器先完成旧应用的停止和删除，之后推进自己持有的变体 Compose 中的业务时间，再启动替代端口。推进使用同一单调计时基线和已确认的宿主时钟切换记录，保留真实产品的时间回退拒绝规则。

若 case 明确指定 BENCHMARK_NOW，则严格保留指定值，包括空字符串、格式错误和早期年份。缺少时钟推进条件或推进失败时应报告夹具错误；不能把它当成产品通过。

## 验证与限制

`test_positive_variant.py` 提取实际 runner 的 `run_startup_variant`，使用真实 Compose 时间推进和启动输入绑定工具，以受控 Docker 替身记录部署顺序及最终配置。验证：替代端口 8099 的时钟前进、旧进程停止发生在部署前、显式空/格式错误/回退值原样传入、原始 Compose 未修改、推进失败不启动且记录 fixture.clock。

另由已有 `test_clock_restart_boundary.py` 使用实际 Go 时钟代码和真实独立进程，验证停止后仍持续 4 秒写入的场景：先推进再停止会真实拒绝，停止完成后再推进则启动成功。

上述单元行为验证不替代完整评测；最终 case 结果与通过率以新的完整证据目录为准。
