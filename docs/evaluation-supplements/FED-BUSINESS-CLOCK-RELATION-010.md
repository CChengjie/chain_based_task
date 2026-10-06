# FED-BUSINESS-CLOCK-RELATION-010：时钟来源应与运行部署对应

唯一索引：`FED-BUSINESS-CLOCK-RELATION-010`。

## 来源与 DAG 对应

补充 `compressed-chains/05_AUT-CUMULATIVE/R/work-order.md` 13.1、13.3、13.4、13.6(a)、13.7(b)、17.8 的测试夹具解释，不新增产品义务。累计 DAG 对应 `COV90-COV90-AUT-CLOCK-OBSERVATION`、`COV90-COV90-AUT-EXECUTION-CLOCK-SOURCE`。断言 ID 保持 `cov90.aut.clock.business-origin.575` 与 `cov90.aut.execution.business-clock-source.655`。

旧判断将 `2026-09-23T` 作为固定日期。但早先 case 会合法启动显式空 `BENCHMARK_NOW` 变体并转入宿主时钟；runner 为防时钟回退，随后恢复时使用其运行观测产生的新基线。本次证据中业务时钟 ledger 标记 `explicit_empty_variant_host_anchor`，工作流及执行时间是 2026-10-04；原日期判断因此没有对应当前部署。

## 真实判断流程

1. 在创建工作流请求前后，记录实际运行容器的 `BENCHMARK_NOW`、启动瞬间及评测器观测时刻。执行时间使用 `cov90-aut-live-create-record` 整个执行过程的独立前后观测。
2. 有效非空 `BENCHMARK_NOW` 的期望业务时间等于实际环境基线加容器启动后的时间；显式空/缺省值按宿主时钟。依据来自 Docker 运行观测，不能用被测产品返回的时间决定期望。
3. `created_at`、执行 `started_at`、`ended_at` 必须落在相应观测区间；执行开始不得晚于结束。使用精确有理秒保留纳秒差异。
4. 夹具上下界增加 5 秒容差，用于容器启动和 Go 进程初始化投影，以及独立观测间隔。它是评测夹具容差，非新增产品 SLA，也不能允许错误日期。
5. 场景中容器或时钟模式改变、缺少请求前观测、部署无法绑定时保留 SKIPPED；产品字段缺失、格式无效、超出时钟区间、执行时间倒置判 FAIL。

原有 clock advancing、restart monotonic 等断言保留，仍验证真实时间推进和重启关系。

## 验证

`evaluation/tools/coverage90/test_business_clock_fixture.py` 验证 controlled/host 模式、实际新基线、错误日期拒绝、纳秒倒置拒绝、无产品值参与期望构造、缺少观测和进程变化保持不可评。新增 runtime 资源登记 manifest 哈希，应用后刷新指纹并自检。该回归不代替产品 evaluation。

运行上下界和精确关系结果保存在 `evidence/business-clock-fixtures/`；只保留实际容器标识、模式、时钟上下界和返回时间字段的投影，不保存容器环境或整个业务响应。工作目录清理后仍可复核证据。
