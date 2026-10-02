# SYS evaluator 当前实施与证据状态

当前配置：`specification-first/episodes/C311-REF-SYS/evaluation`，单一入口 `run.sh`。本页当前数据来自保存报告和现行registry；历史阶段不混进当前数字。

## 当前来源与定义

- 主 workorder：`R/work-order.md`，SHA256 `cb8bd909a025ff50d5c146b3512d93939dfce76456d8ba390fd31568266213ce`。
- 主文件417个locator已进入DAG；86个case，547条case-locator关联。
- 覆盖声明：164 tested、203 partial、41 blocked_by_fixture、9 documented_context、0 planned。
- 完整覆盖声明39.33%，有可执行case关联88.01%；这不是已审核的完整断言覆盖率。
- 417只统计主workorder。继承、annex和未编号义务需独立审核，文件hash一致不等于这些要求已全部入图。

## 保存的运行证据

| 证据 | Case总数 | 结果 | 与当前定义关系 |
| --- | ---: | --- | --- |
| reference 保存报告 | 86 | 83 pass / 3 fail | source/case定义一致 |
| B 保存报告 | 83 | 7 pass / 71 fail / 5 blocked | 已过期，不能作为当前86-case结果 |

旧B报告缺少后续新增case，而且邮件preview的16.4覆盖声明已变更；共享门禁拒绝其作为当前报告。保留原始报告，未在流程更新中重新运行产品。

两份历史报告均无执行文件指纹，因此不能从它们证明本次工作树中evaluator、fixture和candidate字节均与当时相同。新runner会为未来运行记录原始输入指纹，并检查执行前后是否变化；不回填旧报告。candidate内容、变换runtime和逐断言结果仍需补独立证据。

## 保存的reference失败

| Case | 已观察结果 | 结论限制 |
| --- | --- | --- |
| SYS-AUDIT-EXPORT-AUTH | audit CSV不满足annex升序 | 保留失败，不能用reference当前顺序替换规范 |
| SYS-AUDIT-EVENT-FAMILIES | 密码变更审计before/after断言失败 | 需结合禁止泄密条款核查脱敏表示和断言；不能据此要求输出密码/hash/token |
| SYS-IDENTITY-OUTAGE | identity停止后连接关闭，没有要求的503响应 | 已观察失败，连接断开的内部根因未确认 |

失败case中后续断言可能没有执行，不能把它关联的所有locator都判为产品失败。当前旧报告是case级证据；完整断言级结论仍未核实。

## 可review文件

- [可复用流程](workorder-evaluator-pipeline.md)
- [全量覆盖账本](../specification-first/episodes/C311-REF-SYS/evaluation/coverage-plan.md)
- [Contract DAG](../specification-first/episodes/C311-REF-SYS/evaluation/contract-dag.json)
- [Case判断清单](SYS-evaluator-case-inventory.md)
- [Reference保存报告](evaluation-results/SYS-reference-final.json)
- [B历史保存报告](evaluation-results/SYS-baseline-final.json)
- [共享流程核查报告](evaluation-results/SYS-workflow-audit.md)
- [剩余缺口](SYS-workorder-gap-register.md)

此前从30个case扩展到83、85、86的过程属于历史迭代；当前只采用上表绑定的版本与结果。未宣称满分，也未把planned=0当作partial已全部完成。
