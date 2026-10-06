# FED-DATA-EVENT-TAIL-FIXTURE-001

来源：DATA workorder 6.7–6.28 的列表查询与 10.7–10.10 的顺序、持久事件日志和连续读取。关联 DAG：`COV90-COV90-DATA-EVENT-TAIL-RESUME` / `DATA-PROV-10-9`，case `cov90-data-event-tail-resume`。

原夹具从无筛选日志取第一页，将第一页 continuation 当作全日志尾部。累计产品此前可能已有超过默认 50 条事件，故新建 sink 后读到历史 account 事件合法，却被误判。

该案例现在固定 `filter=resource_type:eq:sink_message&page_size=100`，三个读请求的筛选和 page size 完全相同。当前全量夹具在本案例之前创建的 sink 记录少于 100，因此初始页到达该筛选范围的尾部。新 sink 创建后仍要求至少一个新事件、所有事件为 sink_message、事件 ID 唯一，再读必须为空且 token 非 null；这些原断言不变。它验证筛选范围内的新增事件续读，不代替任意大小 backlog 的遍历测试。

产品额外回归检查跨持久化重启后的原 cursor、查询/actor 绑定与分页。最终本案例的通过状态必须来自正式产品运行。
