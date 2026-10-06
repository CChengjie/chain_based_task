# WEB-REPAIR-FULL-RESULT-20261005

08 ref-answer 按全部声明断言计分为 **99.47%（3578/3597）**，达到累计 ≥95% 目标。全量为3578 PASS、1 FAIL、18 SKIPPED，无 NOT_EVALUATED。WEB 新增部分114/123=92.68%，尚未达到单独95%。运行入口仍为 evaluation/run.sh；运行状态仍为 CANDIDATE_FAIL，不能宣称全部测试通过。

| 范围 | PASS | FAIL | SKIPPED | 分母 | 包含跳过项的通过率 |
| --- | ---: | ---: | ---: | ---: | ---: |
| ref 全量 | 3578 | 1 | 18 | 3597 | 99.47% |
| ref 新增 WEB | 114 | 1 | 8 | 123 | 92.68% |
| ref 继承 scope | 3456 | 0 | 10 | 3466 | 99.71% |
| B 旧功能，含控制和生命周期 | 3464 | 0 | 10 | 3474 | 99.71% |

B 是精确选择全部旧功能与控制 case 的诊断，另外123项WEB标为NOT_EVALUATED，formal score为null，不能当作08全量。ref 的runner加权active-DAG分数100和适用断言分数99.97均不能替代包含跳过项的99.47%。合同仍有partial/deferred语义，测试通过率不等于完整workorder语义覆盖。

## 修复与验证

原08参考文件完整归档后，继承07实现，补齐真实公共、职员和管理页面、会话与CSRF、账户保存、请求提交和查询、语言偏好、品牌与内容发布历史及回滚、帮助和弹窗焦点检查。保留CMP自定义字段和RPT报表，CMP工作区在 /compose-workspace。修复内容异步语言响应覆盖、路由注册冲突、profile准备与发布版本绑定、独立账号隔离。

完整Go测试PASS（37.944秒），真实Chromium定向产品和夹具检查分别保留为回归证据，不拼入正式分数。补充索引：WEB-BROWSER-PRODUCT-002、WEB-REAL-FIXTURES-003、WEB-RUNNER-PROFILE-004、WEB-LOGO-PUBLICATION-005、WEB-EVALUATOR-INHERITANCE-006、WEB-HEALTH-CONTRACT-007。各文档注明源workorder条款和DAG节点。007纠正与继承健康接口相冲突的db字段引用；没有增加评测专用健康字段或删除声明。

## 证据与继承

- ref：`compressed-chains/08_WEB-CUMULATIVE/evaluation/evidence/20261005023249-97072-2958930790-candidate`，完整3597唯一记录，运行2887秒。
- B：`compressed-chains/08_WEB-CUMULATIVE/evaluation/evidence/20261005023304-99646-688030261-candidate`，运行2579秒。
- 独立审计：本节点 `evaluation/review/WEB-final-frozen-audit-20261005.json`、`WEB-B-old-scope-audit-20261005.json`。配置、执行器、workorder/DAG哈希、分母、清理和脱敏证据验证通过，敏感信息哨兵命中0。
- 冻结bundle：fa32f07a1357b6703cdcccf03617f0942f023fa3d1b62e3e669dd73429527a99。
- lineage v20：08ref与09B字节一致，SHA256为9c27360a4daac8dc7d4597bee6964705666da9550da59e805531420da047822d；07ref仍与08B一致，全部9组继承验证通过。历史09B与旧lineage均归档。

## 剩余问题

唯一失败为 `late-web-brand-rollback`：真实浏览器未在有界等待中看到 #publication-ready，尚未进入回滚值比较。完整运行的 late-case-2259.json 保留该失败。随后同冻结bundle对 `late-web-brand-rollback` 单case复核通过：1项业务断言及3项生命周期PASS，0 FAIL，其余3593项NOT_EVALUATED；restoration PASS、cleanup 0、敏感信息哨兵命中0。证据为 `evaluation/evidence/20261005032154-43429-2340420847-candidate`，独立审计见 `docs/evaluation-results/ref-chain/WEB-brand-rollback-targeted-audit-20261005.json`。这仅表明同版本单次复核可通过，尚不能确认全量环境中的稳定性或失败根因；不会覆盖全量1 FAIL，也不会将单case结果拼入99.47%或92.68%。

WEB的8项跳过来自六种真实客户端OS/版本、另一个实际配置服务，以及删除生命周期夹具；其余10项来自继承RPT条件业务夹具。每项具体原因见审计JSON和原assertions.jsonl。不会以Chromium模拟客户端证明这些要求。

仅更新08分数记录，保留其他节点及旧记录；未提交Git commit。
