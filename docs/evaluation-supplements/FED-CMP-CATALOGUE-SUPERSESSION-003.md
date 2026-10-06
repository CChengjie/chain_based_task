# FED-CMP-CATALOGUE-SUPERSESSION-003

来源与DAG：CMP work-order 20.1–20.5、annexes/module-catalogue.md 1–6，对应 COV90-COV90-CMP-PROVISIONED-INVENTORY 及 provisioned restart/edit/delete系列case。实现源为05/06 ref的cmp_catalogue_seed.go与嵌入翻译catalogue。

清洁部署生成opaque资源ID，创建City311 namespace、2 modules及14fields、权限、3pages、1chart。RECORD引用实际department_contact ID，字段包含约束和翻译。首次部署持久marker，后续修改或删除资源后重启不得重新seed。存量尚无marker的部署补入缺少的handle，不覆盖现存同handle。初始module无record。

DATA 8.3与16.4在DATA阶段禁止描述compose/automation；后续CMP 18.1要求serve compose、18.11要求API文档覆盖，AUT 14.1要求serve automation。这是累积要求的明确替代，不能同时要求compose文档存在和不存在。因此05/06 data.docs.excludes-unserved-roots保留system/federation/discovery禁止规则；compose与automation排除项解除。未改变单独DATA节点的规则，也没有移除当前仍不served边界的断言。

测试包括初始完整inventory、真实manager部门scope、跨module引用、文件数量限制、重复seed无变更、编辑及删除后重新load不复原。标签来自CMP translation-catalogue.json；boundary_notes缺VI仍保留，由正常语言fallback处理。这里只补provisioning，page/navigation/chart运行时其他缺口需独立验证。
