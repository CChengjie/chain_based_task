# OPS-INHERITED-EVALUATOR-003：累计观察代码与夹具继承

适用 workorder：`specification-first/episodes/C311-REF-OPS/R/work-order.md` 及 `compressed-chains/10_OPS-CUMULATIVE/R/work-order.md`。关联 DAG：10 `R/contract-dag.yaml` 中 inherited 节点和 `LATE-LATE-10_OPS-CUMULATIVE-*` 节点。本索引说明评测观察边界，不添加客户业务要求。

| 唯一索引 | 对应要求 / DAG | 补充观察边界 |
| --- | --- | --- |
| OPS-INHERITED-EVALUATOR-003-01 | 累计 workorder 的 SYS、DATA、CMP、AUT、FED、RPT、WEB、C311 inherited 节点 | 从09继承已经审查的请求、CSRF、分页、业务时钟、外部服务夹具和真实SMTP观察代码。按原case ID更新，保留所有原断言；修复夹具不会自行产生PASS。新增真实变更前后关系断言强化原要求。 |
| OPS-INHERITED-EVALUATOR-003-02 | OPS 3.6、3.11；恢复相关节点 | 额外部署先登记到private owned-project registry。清理仅接受主project派生的restore项目和当前临时目录内同名非symlink Compose文件；禁止借registry清理外部项目。命令有30秒单项目上限、120秒总清理上限；失败记录基础设施问题。 |
| OPS-INHERITED-EVALUATOR-003-03 | OPS全部新增场景 | 夹具准备有240秒观察预算；超时保留BLOCKED/SKIPPED，不改写为业务PASS。该预算属于评测停止条件，不是新增产品SLA。备份和恢复产品命令仍有独立边界。 |

升级前完整 `run.sh/runtime/tools/config` 保存在10 `evaluation/history/ops-before-inherited-evaluator-upgrade-20261005.tar.gz`。逐ID变更清单在 `evaluation/review/OPS-inherited-evaluator-upgrade-20261005.json`：622个共享case更新，1个CMP身份控制case新增；原断言删除数为0，新增继承断言10条，加2条控制断言。10独有6个case、24条业务断言均保留，不将生命周期3条算入新增业务通过率。

10仍绑定自己的workorder与DAG。共享case的依赖顺序与09保持一致；独有OPS case附加于继承项之后。配置验证只证明包的一致性，实际通过率必须从本轮真实运行证据计算，不能移植09或历史10的分数。

OPS-INHERITED-EVALUATOR-003-04 对应 inherited AUT 的秘密排除与 OPS 3.10：公开开发默认 workflow credential 原本也是判定器明确排除的字符串。隔离部署副本将这两种公开默认值替换为本轮随机高熵值，并把同一个值供给独立workflow observer；明确提供的其它凭据不改。此修改不动客户供给文件或workorder，不通过过滤命中假装无泄露。`tools/test_ops_workflow_credential.py` 验证副本与observer一致及明确值保持；真实运行collector仍扫描实际全部凭据值。

OPS-INHERITED-EVALUATOR-003-05 对应 inherited SYS/C311 身份夹具及 OPS3.10：公开证据只对精确 `MAIL_SMTP_USERNAME`、`C311_SMTP_FAULT_USERNAME` 字段脱敏，业务对象中的普通username保持。动态late-context和修改后的副本均为0600。SMTP用户名的实际值仍被独立collector检查是否遗漏，敏感材料不被复制到报告。

OPS-INHERITED-EVALUATOR-003-06 对应 OPS3.10 和恢复隔离节点：sentinel扫描依然检查全部公开证据、响应与日志。仅复用清理边界验证后，识别已登记的本轮派生target Compose文件属于private运行输入；记录具体basename和命中SHA，不把这些必需配置输入误称为产品泄露。未登记、外部路径、公开同名文件和日志仍检测。`tools/test_ops_sentinel_registry.py` 用三个边界验证该区别；免检不产生产品PASS。

OPS-INHERITED-EVALUATOR-003-07 对应 inherited SYS/C311 身份夹具与 OPS3.10：全量运行发现管理集成响应在通用 `items[].configuration.username` 下回显实际SMTP用户名，原字段名脱敏无法覆盖。新增证据适配器从本轮实际Compose/context的精确SMTP配置键获取凭据值，对公开response_summary按值替换，再截取摘要；原始产品响应和全部业务matcher保持。普通业务username、业务session时钟不因字段名相似而被删。`tools/test_response_credential_redaction.py` 覆盖序列化摘要、带引号的值、普通业务用户名与时钟保留。历史原始命中记录保留，不倒改历史结果。
