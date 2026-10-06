# FED-NULLABLE-LATE-CONTRACT-009：空值关系和时间精度

唯一索引：`FED-NULLABLE-LATE-CONTRACT-009`。

## 对应 workorder 与 DAG

- 累计 SYS 源文件 `specification-first/episodes/C311-REF-SYS/R/work-order.md`，13.7（PATCH 只修改 draft）、13.9（preview 保持 published 不变）；06 累计 DAG 节点 `COV90-COV90-SYS-PUBLICATION-BRANDING`、`COV90-COV90-SYS-PUBLICATION-CONTENT`（行为引用以 DAG 的逻辑 task/artifact 为准）。Case：`cov90-sys-publication-branding`、`cov90-sys-publication-content`。对应断言：`cov90.sys.pub-branding.published-unchanged`、`cov90.sys.pub-branding.preview-no-publish`、`cov90.sys.pub-content.published-unchanged`、`cov90.sys.pub-content.preview-no-publish`。
- 06 源文件 `compressed-chains/06_FED-CUMULATIVE/R/work-order.md` 2.8，DAG 节点 `LATE-LATE-FED-COMMON-UTC`；共享 late FED/RPT 适配器也修复 CSV timestamp 解析，以及后续 `compressed-chains/07_RPT-CUMULATIVE/R/work-order.md` 7.1 对应的 `LATE-LATE-RPT-RETENTION` 保留期限判断（不宣称本次已更新 07 评测包）。此变更修复解析及判断方式，不新增或放宽业务期望。

## 判断规则

1. Relational contract 的显式 JSON `null` 与字段不存在必须区别：显式空值可以参与相等判断；字段缺失、数组越界、多个返回值及缺失保存文件仍无法解析关系操作数。`false` 也是合法 JSON。
2. RFC3339 字段允许任意小数秒精度，必须校验日历、时钟及显式时区；要求 UTC 的字段仍只接受 `Z` 或 `+00:00`。
3. 时间关系比较保留原始纳秒及更细精度，使用精确有理秒，不能截断到微秒后误判相等。
4. 七周年保留期按原时区日历增加七年，闰年二月二十九日落在非闰年时为二月二十八日；保留全部小数秒精度。该行为延续原 evaluator 的闰日规则，并非新增产品要求。

## 验证与证据边界

持久回归 `evaluation/tools/coverage90/test_nullable_late_contracts.py` 调用真实 shell 关系解析函数、真实 jq、真实 late UTC HTTP probe。测试覆盖 response/request/saved 三来源的空值与缺失，数组正负下标，计算表达式，非法选择器，纳秒差异、时区等价、非法日期、七年闰日关系。

这些回归不代表任何产品 case 自动通过，最终结果仍需运行 `evaluation/run.sh`。新增 jq/Python 运行资源在 manifest 中登记哈希；应用后需刷新包指纹并自检。
