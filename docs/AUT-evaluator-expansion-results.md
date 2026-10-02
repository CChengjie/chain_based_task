# AUT 累计 evaluator 核查与拓展

本次适用 `compressed-chains/05_AUT-CUMULATIVE`，保留客户约束，不修改 B/reference 产品。

## 覆盖口径

当前累计来源独立枚举 **1643** 个唯一 workorder 定位点，包含 FND 178、SYS 417、DATA 282、CMP 280、AUT 486。由于历史 split 条款，DAG obligation 总数1652，不能拿这个数当唯一定位点分母。所有唯一定位点均已进入 DAG，**来源入图率100%**。

累计已有可执行断言关联501/1643（30.49%）；AUT本章关联279/486（57.41%）。关联范围含旧聚合合同，不能视为每条款全部谓词已覆盖。已独立审核的完整必需断言集合尚未认证，**不能报告完整可执行覆盖达到95%**。规范项、全量定位点、direct assertion关联和active声明分别见 `docs/evaluation-results/AUT-workorder-trace.json`。

新增未测表格行独立入图；缺case的行保留自己的deferred节点，防止借父合同状态伪装已测。`locator-assertion-review.json`逐定位点保留source span/hash、新增case断言及missing_assertions；仅将新探针标为scoped partial。

来源枚举范围为五份R/work-order.md。annex、B/current-system.md和runtime等在本包缺失的规范实体仍需独立补齐和盘点，不能将本次100%入图解释为整个交付全部规范100%。

## 实际拓展

现有54个case保留并修正，新增131个case，总185个。新增范围：

- 工作流handle合法性、重复handle、name/conditions/actions长度与数量边界。
- server-maintained创建字段逐项忽略，missing/unknown members、run_as、record trigger与action引用。
- 10种condition operator各真/假两类创建→测试流程；表达式类型、非法宿主能力、语法/长度输入。
- HTTP_CALL路径、mail recipients、schedule表示、两个列表page_size合法/非法边界。
- PATCH/activation/deactivation缺失及过期If-Match；全部新增受保护操作无会话401；匿名角色授予必须401。
- 两种过去到期引擎场景（SKIPPED条件／token endpoint refused connection），从firing→execution查询→字段、条件、动作、history不可变和restart持久关系；无execution_id时下游not_run，以product precondition failure区分外部fixture缺失。terminal观察预算只限评测资源，不增加产品SLA。
- 更正旧activation期望：选定的active_version是接受的If-Match版本，mutation后version增加一；更正schedule test为合法空对象；按13.8将旧empty BENCHMARK_NOW负向错误期望改为合法健康启动。
- AUT及继承CMP fixture先登录再带管理员会话授予角色，不接受产品专为evaluator设置的匿名授权捷径。
- 请求所需capture缺失时不发送产品请求，记SKIPPED/BLOCKED_BY_FIXTURE。聚合器保留这一事实，不再将未运行断言误报MISSING/CONFIG_ERROR。
- delivery notes按安全解析的单个fenced YAML块检查8个精确顶层key和规范枚举，文本块外伪造相同词语不能通过。移除无规范依据的固定quoted provision ranges要求。launch/test命令仅检查声明形态，尚未独立执行验证其语义；active input全量精确相等、provision number全量验证仍是缺口。

新增case全量索引见 `docs/AUT-evaluator-expanded-case-inventory.md`；观察程序与解释索引见 `docs/evaluation-supplements/AUT-EVAL-001.md`。

## 验证与限制

唯一入口仍为 `evaluation/run.sh`，`--validate-only`通过。共享trace为valid，0错误；3条warning是独立control断言无产品Contract Node，不是遗漏的产品要求。fixture gate4项、聚合器5项、YAML parser5项验证通过。

旧baseline完整保存在 `evaluation/historical-baseline.json`。当前baseline仅是扩展断言身份与预期配置，标pending_current_execution，不能当新运行结果。历史全量运行结果位于 `docs/evaluation-results/AUT-history/`，新增case、DAG和runner变化后不挪作当前证据。

本轮最终reference/B结果已归档于下方版本绑定运行摘要。最终结果以 `docs/evaluation-results/AUT-reference-current.json`、`AUT-baseline-current.json`为准。

缺口集中在触发事件、记录权限/事务、真实执行器与历史、持久调度、重试/OAuth、凭证撤权、外部副作用、跨用户分页、故障恢复。当前reference中 `12_aut.go` 是阶段性实现，不能通过补几个HTTP成功断言认证这些能力；reference失败必须保留，并区分fixture缺失和产品不符合原规范。

## 最终版本绑定执行结果

最终185-case定义的case_fingerprint与两份运行摘要一致；各自使用当前节点的reference/B。下表为逐断言记录数，包含lifecycle；SKIPPED不计作通过或产品失败。

|候选|运行状态|PASS|FAIL|ERROR|未运行SKIPPED|
|---|---|---:|---:|---:|---:|
|reference|CANDIDATE_FAIL|780|166|0|52|
|B|CANDIDATE_FAIL|598|265|0|135|

两种engine firing场景都未产生execution记录，存在性断言明确FAIL。新增10个engine case并不意味着完整验证了10种能力：依赖execution_id的历史、不可变及restart断言未运行，不能称这些字段本身已失败、已通过或已完整覆盖。

- reference engine断言：PASS 6、FAIL 2、SKIPPED 52；全部记录的product前置阻塞 52、fixture阻塞 0、观测预算阻塞 0。
- B engine断言：PASS 0、FAIL 2、SKIPPED 58；全部记录的product前置阻塞 58、fixture阻塞 77、观测预算阻塞 0。

reference/B均清理完成（cleanup_status=0）。部分断言失败不参与旧active集合计分，所以产品失败与旧分数可能看似矛盾；分数不能作为规范覆盖率。主套件使用合法固定BENCHMARK_NOW和tick，空clock独立case保留规范期望。先前路径/端口/空clock主套件INFRA结果不替代以上当前版本证据。
