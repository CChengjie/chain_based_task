# 11 FIN 累计节点

B 精确继承 10ref；ref 在其基础上加入真实生成 API、客户端类型、词汇/翻译/帮助目录、全文件 manifest 与非交互交付验证。评测入口仍为 `evaluation/run.sh`。

最终第二次完整同版 ref：**3646/3671 = 99.32%**，新增 FIN **31/31 = 100%**；B 旧系统诊断 **3611/3640 = 99.20%**。ref 保留 6 FAIL / 19 SKIPPED，B 保留 11 FAIL / 18 SKIPPED；B 新增 31 项 NOT_EVALUATED，不能报告完整 B 分数。两运行 cleanup=0，仍退出 10；达到 95% 不等于全部通过。

当前主 work order 直接 case 关联 28/31=90.32%，累计主文件 1835/2015=91.07%，FIN annex 40/42=95.24%。CMP/City311 单来源分别为 88.93%/89.74%；动态 API 家族、字段 schema、WCAG 和完整来源语义未认证。

详细证据、历史失败与最终版本见 [FIN 结果报告](../../docs/evaluation-supplements/FIN-REPAIR-FULL-RESULT-20261005.md)。继承记录见 [lineage v24](../lineage/ref-b-lineage.json)。最终隐私专审已完成有限范围来源分类，见结果报告安全回执；不宣称完整秘密或 body 语义闭包。
