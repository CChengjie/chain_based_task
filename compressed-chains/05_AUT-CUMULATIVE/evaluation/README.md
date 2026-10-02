# AUT 累计评测

单一入口：`./run.sh --candidate ../ref-answer/customer-system`，或使用当前节点自己的`../B/customer-system`。静态校验入口：`./run.sh --validate-only`。候选源码目录支持相对/绝对路径；运行创建隔离部署并清理自有资源。

当前扩展后的185个case包含121个新增边界case及10个引擎关系场景。固定Exact、payload Invariant及多请求Relational观察按源条款定义，不为reference通过放宽。旧聚合计分仅对active contract集合执行，不能用100分证明workorder完整覆盖。

维护文件：

- `cases.json`、`contract-evaluators.json`、`manifest.json`：实际可执行断言、DAG投影与顺序；`R/contract-dag.yaml`是真实规范图。
- `expanded-case-inventory.json`：新增case到准确source locator/observable/assertion的索引。
- `locator-assertion-review.json`：当前AUT主workorder定位点及缺口；完整必需断言集尚未认证。
- `expand_evaluation.py`：幂等追加当前扩展，包含更正旧授权/版本/notes断言；不会重建父来源的实现。
- `engine_cases.py`、`engine-case-inventory.json`：真实过去到期firing→execution/history观察；缺记录是product precondition failure，后继not_run。
- `build_locator_review.py`、`sync_current_inventory.py`：当前主workorder独立盘点与缺失行入图。缺case行另建deferred节点，不继承父合同通过。
- `refresh_expectations.py`：按实际定义刷新配置指纹及预期身份。仅生成配置，不产生执行通过证据。`historical-baseline.json`保留旧配置。
- `parse_delivery_notes.rb`：安全解析单个`yaml` fenced块为数据，不执行文档内命令。parser源码SHA绑定manifest与case fingerprint。
- `test_fixture_gate.py`、`test_fixture_aggregation.py`、`test_delivery_notes_parser.py`：缺前置capture不发请求、明确BLOCKED、真实FAIL不被吞掉、YAML安全解析的回归检查。

维护顺序：先审查条款与case，更新扩展，再生成locator review及当前inventory，更新继承来源和版本迁移记录，刷新expectation配置，静态校验，最后运行reference/B。不得用刷新配置冒充运行。`author-evaluation.rb`是历史初版生成器，直接执行会丢失本次扩展，应先审查其输入与迁移逻辑。

当前完整报告和覆盖口径见仓库`docs/AUT-evaluator-expansion-results.md`；观察索引为`docs/evaluation-supplements/AUT-EVAL-001.md`。依赖外部执行器、事件、OAuth/retry、真实调度和跨范围权限的合同仍需夹具与断言；源入图100%不代表这些合同已通过或已完整评测。

## CASE90 current report

The current direct workorder-to-case ledger and configuration gate are in
`docs/evaluation-results/coverage90/summary.md` and `summary.json`.
These supersede earlier case-association totals, but do not replace historical
runtime evidence or certify full semantic coverage. Current candidate verification
is recorded separately in that directory with definition fingerprints.

The integrated case fragments are maintained in `tools/coverage90/`; rebuild and
validate them using the CASE90 steps in `docs/workorder-evaluator-pipeline.md`.
Supplemental source/DAG/case indexes are in `docs/evaluation-supplements/`
(`FND-SYS-EVAL-002`, `DATA-CMP-EVAL-002`, `AUT-EVAL-002`, `COV90-RUNTIME-001`).
The single product evaluation entry point remains this directory's `run.sh`.
