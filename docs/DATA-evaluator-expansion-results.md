# DATA evaluator 核查与拓展结果

**95%以上的完整workorder覆盖目标尚未实现，不能用评测通过率或入图率替代。** 本次已实际维护评测包并完成当前定义的reference/B全量运行；没有修改产品。

## 当前覆盖口径

| 指标 | 当前值 | 含义 |
|---|---:|---|
| 已解析主文件定位点入图 | 877/877 =100% | FND178、SYS417、DATA282；不是全规范语义认证 |
| 有可执行断言关联 | 308/877 =35.12% | 有关联不代表该条所有谓词已验证 |
| 有直接source断言标注 | 39/877 =4.45% | 新断言/重审断言精确标注来源；旧映射多数还未逐断言审核 |
| 原规范项关联 | 256/743 =34.45% | 从主文件定位点中按当前分类标为normative的项 |
| DATA主文件自身关联 | 56/282 =19.86% | 本节点新要求，另外有39项直接source标注 |
| 完整必需断言集合审核 | 未完成 | 不能认证95%以上完整覆盖 |
| Annex独立盘点 | 8文件、74编号定位点 | 另有JSON内容；未完成DAG/断言闭包，未隐藏在877分母内 |

覆盖账本区分487个planned assertion gap、251个partial/旧映射未重审、5个bearer fixture blocked及134个context/definition。旧projection仍因schema兼容显示49 active、88 partial、352 deferred；这些标签不能用作完整workorder认证。尤其不应把全部352项解释成“缺夹具”：很多是尚未实现断言。

## 实际改动

1. DAG绑定当前FND/SYS/DATA版本，補齐字母子项与独立表格行，记录源行段和文本SHA256，去除旧split重复分母。迁移库存不等于独立语义审核。
2. 增加32个case、74个source标注断言：明确保护路由的未认证矩阵，HMAC原始字节/缺失/畸形/过去未来时间分区，文档逐操作描述与稳定关系，当前DATA交付声明。
3. 删除两个完全重复case，恢复三个原来不在manifest/projection中的已有case；134个case、1002个原子断言配置现在可通过自己的校验。
4. 修复runner静默忽略`sink_signature`和`auth_fixture`的问题。签名现在真实计算；缺身份服务token仅阻塞相关case，不伪装成产品失败。
5. 六个继承delivery-note断言按DATA17.2、17.6、17.8、17.10覆盖规则改为当前期望，记录`supersession-review.json`。没有把旧键集合强加给当前交付。
6. 文档格式保持开放：OpenAPI观察器不认识另一合法格式时标`blocked_by_observation`；允许顶层认证继承与公开默认值。缺少endpoint的404不由格式保护豁免。
7. 定向诊断明确`complete_inventory=false`、总分null并禁止release使用；最终当前报告来自最后一次完整运行，没有拼接历史case结果。

## 最后一次完整运行

| 候选来源 | PASS断言 | FAIL断言 | BLOCKED断言 | 有断言case的状态 | 仅setup case |
|---|---:|---:|---:|---|---:|
| ref-answer | 959 | 35 | 11 |113 PASS、18 FAIL、1 BLOCKED|2|
| B |792|202|11|81 PASS、50 FAIL、1 BLOCKED|2|

每次完整遍历134个注册case，另外有3个生命周期断言，共1005条断言记录。两个restart/recreate setup case本身不产生断言行，后续关系case观察其结果。

ref-answer的已执行断言通过率为96.48%，B为79.68%。**这些是运行诊断比例，不是workorder覆盖率。** runner旧字段`requirement_coverage=489/489`只是Contract注册库存，不是877项需求全测；只计active合同的分组得分同样不能说明partial已经完整。

当前reference保留的35个失败包括：gateway/events未认证访问返回404（2断言）、10个明确DATA操作缺API描述（20断言）、账户关联未知token操作（6断言）、5个继承启动诊断观察、2个继承shutdown观察。最后7项需继续核对规范/观察adapter/实现，不能仅依据聚合FAIL判定全部关联条款都失败。11个blocked断言全属于`data-oauth-export-basic`，原因是缺少可达City身份服务和有效bearer正向夹具。

HMAC观察器回归3个测试/24断言，文档格式negative specimens回归2个测试/8断言均通过。共享trace为valid、0错误；唯一警告是控制断言未挂业务Contract，这是控制项而非需求覆盖。

## 尚需补齐的实质范围

DAL的数据类型/存储模型、原子事务、annex限定的完整列表边界与并发version、异步操作正向/失败/重启、CSRF/CORS与身份关联、耐久domain-event日志、有效bearer签发/撤权/范围交集、export快照与过滤/限流、原子import和终态audit、CLI import/export等仍有大量缺口。管理员正向会话、可冻结时钟、事务故障和耐久观测夹具也需补齐。

每条定位点的具体状态和missing assertions维护在节点`evaluation/coverage-plan.json/md`。补充观察细则及精确来源/DAG/case索引为`docs/evaluation-supplements/DATA-EVAL-001.md`；全量case判断方式和期望为`docs/DATA-evaluator-case-inventory.json/md`。

当前机器汇总为`docs/evaluation-results/DATA-current-results.json`；原始完整证据为`DATA-reference-full.json`及`DATA-baseline-full.json`、配套assertions与inputs。带before-note-migration、before-docs-adapter及expanded名字的报告是历史或定向诊断，不能替代最后当前完整结果。记录的candidate路径/镜像和声明输入仍不构成独立候选源码revision、外部身份部署或全部helper执行内容认证。
