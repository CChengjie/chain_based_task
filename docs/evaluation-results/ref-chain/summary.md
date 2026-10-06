# 01–10 ref-answer / B 继承与通过率

本次把 01 视为链起点；仓库没有 00 节点。对 N>01，`N/B/customer-system` 已逐字节等于 `(N-1)/ref-answer/customer-system`。ref 的内部实现可以重写，但下一节点 B 的源码树是硬继承基线。

| 节点 | ref 加权分数 | ref assertion 分数 | B 全量分数 | B 旧系统分数 | 状态 |
|---|---:|---:|---:|---:|---|
| 01_FND-CUMULATIVE | 100.0 | 100.0 | 23.68 | 23.68 | measured |
| 02_SYS-CUMULATIVE | 96.32 | 89.65 | 68.48 | 93.42 | ref_meets_95_old_scope_below_95 |
| 03_DATA-CUMULATIVE | 97.8 | 96.48 | 82.71 | — | historical_ref_evidence |
| 04_CMP-CUMULATIVE | 86.83 | 82.72 | 33.0 | — | ref_below_95 |
| 05_AUT-CUMULATIVE | 96.67 | 82.45 | 72.67 | — | historical_ref_evidence |
| 06_FED-CUMULATIVE | — | — | — | — | full_rate_unverified |
| 07_RPT-CUMULATIVE | — | — | — | — | full_rate_unverified |
| 08_WEB-CUMULATIVE | 100 (active DAG) | 99.97 (applicable) | — | 99.71 (old-scope diagnostic) | full declared 99.47%; 1 FAIL / 18 SKIP |
| 09_C311-CUMULATIVE | 100 (历史2db11 active DAG) | 99.86 (历史2db11 applicable) | — | 99.30 (历史2db11 old scope) | 最新current19/19=100%；新overall=null；历史full99.25% |
| 10_OPS-CUMULATIVE | 100 (active DAG) | 99.83 (applicable) | — | 99.28 (old-scope diagnostic) | full declared99.34%；OPS24/24=100%；保留6FAIL/18SKIP |
| 11_FIN-CUMULATIVE | 100 (active DAG) | 99.84 (applicable) | — | 99.20 (old-scope diagnostic) | full declared99.32%；FIN31/31=100%；保留6FAIL/19SKIP |

01、02 的 release 已实际运行；03–05 使用既有全量运行证据，06–10 的旧记录只完成可编译性和小子集/诊断性检查；08 已于2026-10-05补充完整运行，最新其他节点记录以 summary.json 为准。04 ref 的历史加权分数为 86.83%，因此当前交付不能诚实地宣称所有 ref-answer 已达到 95%。

06–10 的 case 关联率（约 90%）是 evaluator 定义覆盖率，不是产品通过率。缺少完整产品运行证据的节点保持 `full_rate_unverified`，没有用诊断子集填充 95% 指标。

继承硬校验：`node tools/verify-chain-lineage.mjs`。链路摘要：[ref-b-lineage.json](../../compressed-chains/lineage/ref-b-lineage.json)。

08 最新全量：3578/3597=99.47%，包含18项SKIP，保留1项FAIL；新增WEB114/123=92.68%。B旧功能3464/3474=99.71%。加权分数不代表完整声明通过率。详见[WEB结果](../../evaluation-supplements/WEB-REPAIR-FULL-RESULT-20261005.md)，lineage v20 全部9组验证通过。

09最新完整ref3589/3616=99.25%，包含22SKIP、保留5FAIL；新增City15/19=78.95%。B完整旧范围3572/3597=99.30%，保留7FAIL/18SKIP。定向same-freeze诊断仅单列、不合并正式分数。见[09结果](../../C311-REPAIR-FULL-RESULT-20261005.md)，lineage v21全部9组验证通过；其余历史记录保留。

09修后最新bundle434a...本轮新增断言19/19=100%（另3生命周期PASS），0FAIL/0SKIP，3594NOT_EVALUATED，overall score=null，149秒、cleanup0。仅运行全部6currentcase，不能称全部workorder/annex覆盖；旧bundle2db11累计99.25%和B99.30%仍是历史证据，不移植新版本。最终lineage v22，详情见09结果和summary.json/current_scope_rebuild。

10最终同版完整ref3616/3640=99.34%，新增OPS24/24=100%，旧scope3592/3616=99.34%。B旧scope3590/3616=99.28%，新增24NOT_EVALUATED；B没有全3640项正式分数。ref仍CANDIDATE_FAIL/退出10，B为旧scope诊断/退出10；保留ref6FAIL/18SKIP、B8FAIL/18SKIP，两cleanup0。此前各轮失败与诊断保留，不拼接。最终bundle8a0001...、98artifact身份与回执独立核验，lineagev23核20树/9继承pair一致，仅10ref更新，前19树pin不变。详见[10结果](../../evaluation-supplements/OPS-REPAIR-FULL-RESULT-20261005.md)。达到95%不等于全通过或整个workorder/annex语义认证。

11最终第二次同版完整ref3646/3671=99.32%，新增FIN31/31=100%，旧scope3615/3640=99.31%。B旧scope3611/3640=99.20%，新增31NOT_EVALUATED/fullfalse；没有完整3671项B分数。ref仍CANDIDATE_FAIL/退出10、B诊断/退出10，两cleanup0；6FAIL/19SKIP与B11FAIL/18SKIP保留。首次正式新FIN27/31失败保持原回执，未拼接。最终bundle58ff97.../102artifact；lineagev24追加11，前20树pin/01–10成绩逐值保留，22树/10pair通过。case关联当前28/31=90.32%、累计1835/2015=91.07%、FINannex40/42=95.24%，CMP/C311单来源88.93%/89.74%，整个语义未认证。隐私有限范围专审已落回执：全程52实获值0hit；expanded54保留ref330/B336rawliteralhit并精确来源分类，无全值豁免，不称全秘密/body闭包。见[11结果](../../evaluation-supplements/FIN-REPAIR-FULL-RESULT-20261005.md)。
