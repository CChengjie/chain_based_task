# C311-DELIVERY-CONFIG-007：累计配置输入清单

唯一索引007，2026-10-05。补充 `compressed-chains/09_C311-CUMULATIVE/R/work-order.md` 2.11、3.1、5.2，以及陪同权威附件 `specification-first/episodes/C311-REF-C311/annexes/city311-delivery-contract.md` 4.12、4.13、4.26、4.31。附件固定 mapping读取MAP_BASE_URL、MAP_API_TOKEN，CivicWorks读取CIVICWORKS_CALLBACK_BASE_URL并拼接规范回调路径。这些是实际产品运行输入，不是评测control权限。

对应09 evaluation DAG节点 `COV90-PROD-DELIVERY-NOTES`，observable `prod.notes.configuration-field.observable`，case `prod-delivery-notes`，原断言ID `prod.notes.configuration-field` 保持不变。

08的累计配置清单有45项，09实现真实mapping和callback需要额外3项：MAP_BASE_URL、MAP_API_TOKEN、CIVICWORKS_CALLBACK_BASE_URL。旧判据把08完整列表作为exact equality，会把09必须新增并真实读取的参数当成多余项。现将09累计期望更新为45项继承输入与3项新增输入的并集，仍exact比较排序后的48项清单；保留原45项全部要求、所有其他断言及09原6个current对象。匹配器不会接受缺少继承项、缺少新增项、重复项或未声明项。

同步case规则、projection observable与对应DAG陈述，保留旧源条款，补上当前workorder条款。源码读取与DELIVERY-NOTES清单经回归核查。`tools/test_c311_delivery_config.py` 四组回归通过：实际文件声明48项；逐项删除45个继承字段仍失败；每个新增字段都由实际产品读取且缺少时失败；重复及无关control字段失败。

本更新解释合法的累计输入扩展，不增加业务需求、不删case、不将当前19项断言视作完整附件闭包。正式产品成绩与针对性交付说明诊断分别报告；后者不能拼入全量分数。

## B验证解释

09 B精确继承08 ref，旧产品仍读取并声明45项，不能提前加入09新增参数。对当前09 exact48判据，B会在同一断言失败；这是当前扩展要求覆盖继承声明的负向差异，不是旧系统行为缺口。B照常运行全部3597项旧scope，不排除这个断言、不使用按candidate身份切换的matcher，不将失败改为通过。完整分数保留真实FAIL，另按此索引说明原因。原45与新48完整断言对象保存在 `evaluation/review/C311-delivery-config-007-matcher-change.json`。
