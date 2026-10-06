# AUT-PROJECTION-VALIDATOR-INDEX-001：累计评测配置自检索引

唯一索引：`AUT-PROJECTION-VALIDATOR-INDEX-001`。

## 范围与来源

修改 `compressed-chains/05_AUT-CUMULATIVE/evaluation/run.sh` 的 `validate_config_v5` 配置自检，验证 `config/cases.json`、`config/manifest.json` 与 `config/contract-evaluators.json` 的一致关系。本项是 evaluator 实现优化，不补充产品 workorder 义务，也不新建产品 DAG 节点。

配置检查依然遍历每个累计 DAG observable 的 assertion IDs，确保它们对应且只对应一个 case 断言；case scope、候选系统/B/ref角色和control角色保持原有判断。

## 修改与验证

原代码为每个 DAG assertion 再次展开整个 case 清单，05完整配置自检出现超过三分钟的高CPU运行。现在只展开一次 case 清单，再按 assertion ID 建立分组数组索引，重复 ID 仍保留在数组中，由原来“必须恰好一个映射”的检查拒绝，不会因覆盖索引值漏检。

持久回归：`compressed-chains/05_AUT-CUMULATIVE/evaluation/tools/coverage90/test_projection_index.py`，提取并运行真实 runner 配置验证表达式及完整当前配置，验证：

- 合法完整配置接受。
- case 断言 ID 重复拒绝。
- projection 引用缺失断言拒绝。
- node 对应 case 缺少 B 角色拒绝。
- node scope 与 case scope 不一致拒绝。
- control角色与case角色不一致拒绝。

六项回归全部通过；本机完整 projection 表达式验证约 0.735 秒，六项总耗时约 4.555 秒。该耗时仅指此表达式，不能当成整个 evaluation 或全部配置检查耗时。修改不改变case数量、case判断条件、score或历史运行证据。
