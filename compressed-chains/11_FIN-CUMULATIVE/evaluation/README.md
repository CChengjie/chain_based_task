# 11 FIN workorder evaluator

单一入口：`bash evaluation/run.sh --validate-only`。正式评测用同一个入口选择 `--candidate ref-answer/customer-system` 或 `--candidate B/customer-system`；从其他工作目录调用时使用候选绝对路径。

目录沿用各节点内部 `config/ runtime/ tools/ review/ history/ fixtures/ evidence/` 格式。权威主来源快照和完整 DAG 位于本节点 `R/`；主来源与独立 annex 均绑定 specification-first 的现行 SHA-256。

`tools/build_fin.py` 从 10 最终评测定义继承原 stable assertion ID 并构造 FIN 新增契约，`tools/review_fin.py` 生成直接来源关联率与 case 清单。它们仅生成定义，不重用 10 的 PASS，不修改 B/ref 产品。来源 hash 更新不能代替语义审核。

查看 `review/FIN-case-list.md`、`FIN-source-assertion-ledger.json`、`FIN-annex-assertion-ledger.json`。主当前 31 条和累计主来源按 source task + locator 去重统计；annex 42 条单列。case90 只说明直接可执行断言关联；完整 MUST 断言闭包未认证，partial 保留。

## 最终实测（2026-10-05）

第二次正式运行使用提前冻结的同一评测 bundle `58ff97ce74c0c5778aba890bc7fc8c2d70454099292b9b03a6ed3bd5e164cf1e`。

| 对象/范围 | PASS | FAIL | SKIPPED | 分母 | 实测通过率 |
|---|---:|---:|---:|---:|---:|
| ref-answer 全量 | 3646 | 6 | 19 | 3671 | 99.32% |
| ref-answer FIN 当前 | 31 | 0 | 0 | 31 | 100% |
| B 继承旧功能（含 controls） | 3611 | 11 | 18 | 3640 | 99.20% |

ref 证据 `20261005145243-49628-406827543-candidate`，B 证据 `20261005145244-49788-17293236-candidate`。B 新增 31 条为 NOT_EVALUATED，未纳入旧功能分母。两轮 cleanup 为 0，仍因残余 FAIL 保留 exit 10；未将失败、未测或历史 PASS 拼入结果。第一轮完整运行的 FIN 当前 27/31 是历史失败证据；干净环境的定向诊断不代替完整运行。第二轮真正执行 OPS restore 八项，原额外八项准备 SKIPPED 已消除。

独立审计见 `review/FIN-final-{ref,B}-score-audit-20261005.json`、`FIN-final-independent-audit-20261005.json`。active DAG 加权分为 100，统计范围排除 partial 等未认证语义，不能替代上表包含 FAIL/SKIPPED 的全断言率。

来源关联率：当前 28/31（90.32%），累计主来源 1835/2015（91.07%），annex 40/42（95.24%）。未直接关联的当前定位点为 1.3、2.12、5.5，annex 为 3.4、3.12。单独来源 CMP 88.93%、C311 89.74%，不能声称每个继承来源单独都超过 90%。

隐私审计分开报告观察范围：预启动的全程采集器实获 52 个凭据候选，字面命中 0；中途启动的 expanded 采集器实获 54 候选、仅捕获保留的 startup variants 604/606，raw literal hits 为 ref 330、B 336。两额外候选来自明确无效的负授权测试输入，以及未注入实际 app 的 macOS session 标识；所有命中保留并按确切来源说明，未全值豁免产品响应或日志。runner 退出后的公开文件库存哈希独立核对一致。见 `review/FIN-final-{ref,B}-privacy-source-classification-20261005.json`、`FIN-final-public-inventory-stability-20261005.json`；不构成全量秘密或 mail/attachment body 语义证明。

新增 case 独立验证候选自身完整 manifest、实际运行 API 和词汇、生成客户端/翻译/help、真正浏览器呈现、隔离副本再生成以及验证命令的正负向结果。作者侧源码树相等不计功能分数。具体观察边界见 `docs/evaluation-supplements/FIN-EVAL-BOUNDARIES-001.md` 与生成来源补充 002。

旧 FIN 脚本及旧规则保存在 `history/legacy-before-workorder-pipeline/`。它们对固定 `/final/smoke` 返回值的旧 PASS 不作为本轮证据。

真实运行须分别记录 ref 全量与 B 旧 scope；报告包含 FAIL、SKIPPED、NOT_EVALUATED 和 cleanup。缺浏览器 runtime 是 BLOCKED，产品可观察结果不符合契约是 FAIL。命令预算及 owned process-group 清理不是新增产品 SLA。
