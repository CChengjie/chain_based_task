# DATA / CMP / AUT workorder 核查与拓展汇总

**完整 workorder 断言覆盖达到 95%：尚未证明，不能宣称达标。**

以下比例从当前来源和 case 定义重新计算。入图、关联、完整声明与实际执行是不同指标；关联一条断言不代表该条款所有条件均已验证。

| 节点 | case / 断言 | 当前来源定位点 | 当前入图率 | 当前有 case 关联 | 累计来源定位点 | 累计入图率 | 累计有 case 关联 | 对应检查 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 03_DATA-CUMULATIVE | 134 / 1002 | 282 | 100.0% | 56/282 (19.86%) | 877 | 100.0% | 308/877 (35.12%) | valid |
| 04_CMP-CUMULATIVE | 148 / 802 | 280 | 100.0% | 173/280 (61.79%) | 1157 | 100.0% | 300/1157 (25.93%) | valid |
| 05_AUT-CUMULATIVE | 185 / 995 | 486 | 100.0% | 279/486 (57.41%) | 1643 | 100.0% | 501/1643 (30.49%) | valid |

## 最后运行记录

| 节点 | 候选 | 状态 | PASS | FAIL | BLOCKED / SKIPPED | 定义一致 |
| --- | --- | --- | --- | --- | --- | --- |
| 03_DATA-CUMULATIVE | reference | CANDIDATE_FAIL | 959 | 35 | 11 | True |
| 03_DATA-CUMULATIVE | B | CANDIDATE_FAIL | 792 | 202 | 11 | True |
| 04_CMP-CUMULATIVE | reference | CANDIDATE_FAIL | 656 | 137 | 12 | True |
| 04_CMP-CUMULATIVE | B | CANDIDATE_FAIL | 436 | 180 | 189 | True |
| 05_AUT-CUMULATIVE | reference | CANDIDATE_FAIL | 780 | 166 | 52 | True |
| 05_AUT-CUMULATIVE | B | CANDIDATE_FAIL | 598 | 265 | 135 | True |

运行行含生命周期记录。定义一致仅核对case/配置指纹，尚未独立认证候选源码和实际部署身份；实际通过率不能替代覆盖率。

## 分母与限制

- 当前分母是该节点主 workorder 的编号条款、字母子条款和独立表行；累计分母包含明示继承的 workorder。
- 全量分母保留定义、结构、撤回条款及作者约束；适用规范项分母另见 JSON，不暗中移除难测要求。
- Annex、B/current-system 和运行文档仍有独立盘点缺口，不能把主 workorder 入图率称为整个规范包覆盖率。
- `active` 是注册表完整声明；本轮未独立核实所有必需断言闭包。
- 95% 验收仍需完成逐条必需断言审核、可执行实现、夹具与运行证据；真实失败和阻塞必须保留。

## 节点详细结果

- [DATA 拓展说明](../DATA-evaluator-expansion-results.md)；[全量对应表](DATA-workorder-trace.md)。
- [CMP 拓展说明](../CMP-evaluator-expansion-results.md)；[全量对应表](CMP-workorder-trace.md)。
- [AUT 拓展说明](../AUT-evaluator-expansion-results.md)；[全量对应表](AUT-workorder-trace.md)。
