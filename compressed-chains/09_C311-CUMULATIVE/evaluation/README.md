# 09_C311-CUMULATIVE workorder evaluator

单一入口：`bash evaluation/run.sh --validate-only`；产品评测：`bash evaluation/run.sh --candidate ref-answer/customer-system`（路径相对于调用目录）。

继续沿用 node-local config/runtime/tools/review/history/fixtures/evidence 布局。DAG/源快照在本节点 R 下；权威来源为 specification-first 的当前 workorder，来源变化须重审并重建。

来源→断言→case 的直接关联率与实际 PASS 分开。所有新增合同仅声明已实现具体观察范围；不声称完整断言闭包。缺 IdP、真实浏览器、业务操作映射或备份/恢复夹具会逐断言 BLOCKED。已知产品操作返回不符合约定的结果仍 FAIL。

**候选冻结限制**：当前 workorder 为作者草案，累计规格库存继承前节点；legacy compressed 候选不是已认证的 accepted predecessor。不得将旧专项报告或父节点运行证据作为本节点的新验证证据。

历史原文件保存在 history/legacy-before-workorder-pipeline，内容 SHA256 清单可核查。继承 API runner 仍有依赖捕获/历史顺序，新增 adapter case 独立 setup/cleanup；尚未宣称全链显式依赖重构完成。
