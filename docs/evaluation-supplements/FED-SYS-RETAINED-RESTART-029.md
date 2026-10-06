# FED-SYS-RETAINED-RESTART-029

源：`06_FED-CUMULATIVE/R/work-order.md` FED §4.2、§5.4。DAG case：`late-fed-restart-check-index`（交付可重复验证索引，原partial保持）；继承SYS部署持久化要求。新脚本在`ref-answer/customer-system/verification/fed_retained_restart.py`，交付命令 `python3 verification/fed_retained_restart.py --run`。

实际验证slice：编译当前交付Go源（CGO0/Linux/当前Docker架构），仅用PostgreSQL16和Alpine3.20运行，不下载预构建City产品。创建有唯一owner label的独立network、PG/app容器和数据库/data/attachments三个persistent volumes；随机host-loopbackAPP_BASE_URL、实际host clock、不供应BENCHMARK_NOW；有界等待真实readyz200。真实public local login取得cookie及CSRF；创建namespace/module/FILErecord和真实UTF8text附件，读取account/session/metadata/bytes；仅restart app container，保留相同PG及全部volumes；原始session仍认证同actor、CSRF稳定、account、namespace/module/record/attachmentresponse逐值一致，实际attachmentbytes一致。PG containerID也必须不变。

finally清理逐个核查对应resource的唯一label；只删本次owner资源，不按通用前缀删其它任务。每条Docker操作和HTTP均有期限；失败仍清理，assertion失败或cleanup失败返回非零。超时错误不回显带秘密的Dockerenv参数。曾用不允许的MIME导致真实422验证失败路径及cleanup，最终夹具遵守既有允许的text/plain合同；未改产品validation。

公共操作索引：`POST /api/v1/session`，`GET /api/v1/session`，`GET /api/v1/account/profile`，`POST /api/compose/namespaces`，`POST /api/compose/namespaces/{namespace_id}/modules`，`POST /api/compose/namespaces/{namespace_id}/modules/{module_id}/records`，`GET /api/compose/attachments/{attachment_id}`。

限定：这是真实部署retained-restart的local-session、CMP定义/FILE记录、附件slice，不等价于FED4.2所有用户/关联/权限/报告/调度/审计等实体全部持久化，也不等价于federated provider session或IdPlogout。将assurance_restart绑定到交付脚本/命令/公共operations只使索引case能够检查真实可重复代码；保持原partial，不把静态索引promotion为完整行为覆盖。最终产品分数必须以源码及case指纹一致的evaluation重新执行为准。

验证：真实Docker重启脚本PASS，原session与metadata/bytes一致，ownedcontainers/network/3volumes已清理；运行证据`compressed-chains/06_FED-CUMULATIVE/evaluation/evidence/repair-regressions/v15-027-034/029-real-retained-restart.json`。
