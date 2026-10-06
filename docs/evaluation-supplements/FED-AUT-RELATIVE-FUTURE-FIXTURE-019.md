# FED-AUT-RELATIVE-FUTURE-FIXTURE-019 — 从实际业务时间构造未来调度

来源：`specification-first/episodes/C311-REF-AUT/R/work-order.md` 5.17(a)、13.4、13.5、13.7及13.7(b)。case：cov90-aut-future-under-benchmark；DAG：COV90-COV90-AUT-FUTURE-UNDER-BENCHMARK；断言：cov90.aut.future-under-benchmark.create.631、cov90.aut.future-under-benchmark.not-yet-due.632。

旧夹具固定2026-09-24为未来，但累计运行含合法空BENCHMARK_NOW变体，受控时钟已前进到2026-10-04，原日期实际上已到期，不能继续期待不执行。保持工作流先创建且未激活，从真实创建响应created_at构造24小时后的UTC调度时间，通过正常PATCH写入后再激活。激活与恢复使用各次真实响应捕获的版本，保留If-Match校验，不硬编码旧版本。

时间推导先忽略RFC3339的亚秒部分，再增加86400秒；目标仍至少相差86399秒，足够覆盖本case两秒观察。若创建时间缺失、不是有效UTC时间、PATCH失败或没有返回有效version，夹具不具备前置条件，不报告未来调度通过。保持items==[]的实质未到期检查，不改为允许已有执行。

验证：正式jq capture表达式接受真实纳秒时间并正确跨年，05/06配置验证及实际候选case重跑另行记录。新增PATCH为夹具控制，不增加断言覆盖数；执行结果仍须从真实调度器观察。
