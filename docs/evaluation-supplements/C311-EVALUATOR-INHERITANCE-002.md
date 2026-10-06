# C311-EVALUATOR-INHERITANCE-002：09继承最新08评测

2026-10-05。本索引补充评测执行与继承规则，对应 `compressed-chains/09_C311-CUMULATIVE/R/work-order.md` 1.2、2.1–2.12、3.1–3.5、4.1–4.5、5.1–5.4、6.3。既有 `C311-OPS-EVAL-001` 的具体领域判据保持不变。

09单入口仍为 `evaluation/run.sh`。继承最新08全部1033个case的完整定义，保留09原有6个current case完整对象；共1039个case、3616个唯一原子断言（含3项生命周期），其中09 current为19项断言。来自08的1030个非控制case进入09 inherited，3个case为控制。08新增WEB的123项断言在09属于旧功能，不因本节点未实现新领域功能而被移除。

最新08的runtime、tools、fixtures与runner进入09，补齐真实HTTP夹具、观察证据、分页、浏览器profile、等待预算和退出清理。配置沿用最新08有效seed和排序，补充原09缺失的CMP目录登录/会话控制。WEB健康断言沿用既有FND接口的 `database` 字段，参见 `WEB-HEALTH-CONTRACT-007`；只同步09 DAG中这项继承观察陈述和08 DAG快照哈希，没有修改09新增领域判据。

09自己的workorder、来源引用、6个current case和9个delta projection节点保持原样。最新08的1531个projection节点转为09 inherited，并令B对旧功能的验证期望为PASS。新旧控制引用、断言清单、配置指纹、执行器哈希经过刷新。修改前09配置、执行代码、工具、夹具和审查材料归档于 `evaluation/history/before-08-evaluator-inheritance-20261005.tar.gz`；原DAG另以源SHA校验后归档于 `evaluation/history/contract-dag-before-08-evaluator-inheritance-20261005.yaml`。历史运行evidence保持原位。

## 权威附件与前置条件

权威附件存在：`specification-first/episodes/C311-REF-C311/annexes/city311-delivery-contract.md`，SHA256为 `92a915ca521111f5d72997fbd61ac54b4757e9bdb13612c1bd9572a9c48c0175`。该episode的workorder与09当前workorder字节一致，09 `review/annex-manifest.json` 已有附件绑定。不能将当前缺少可执行夹具称为缺少权威需求。

当前4个领域case共14项断言需要真实、审查过的 `LATE_C311_OPS_FIXTURE_JSON`：身份与提交体、已创建记录/工作流/报表、回调状态与签名、外部mapping/CivicWorks/mail观察和命名结果控制。未提供这些能力时按实际前置缺失BLOCKED，不能填入合成PASS或从待测结果反推期望。另2个common case共5项断言检查UTC与交付说明，无须该领域夹具。附件inventory的 `not_independently_certified` 状态仍然成立；19项current断言并不构成整个附件语义闭包。

## 自检

配置验证PASS。独立检查证明6个current对象、9个delta节点和09 behavior源绑定未改变；最新08的1033个case逐对象完全继承；3616项声明没有重复ID。

继承回归通过：真实HTTP全分页3个边界场景（1001条、显式低页大小、超过2000条预算）、安全实际观察7项、真实case配置驱动的WEB runner profile接口5项、释放等待监督4项。上述结果只验证评测执行基础设施，不是09产品正式分数。产品通过率必须来自冻结后分别运行ref和B的实际证据，SKIPPED和NOT_EVALUATED不算PASS。
