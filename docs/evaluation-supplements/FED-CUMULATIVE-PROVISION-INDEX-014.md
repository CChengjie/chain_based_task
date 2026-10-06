# FED-CUMULATIVE-PROVISION-INDEX-014 — 累计交付条款编号检查

状态（2026-10-04）：已窄合并，05/06完整Go测试与配置验证通过；正在重跑受影响case。补丁前完整成绩保留为历史快照，不作为修改后版本分数。

补充来源：`specification-first/episodes/C311-REF-DATA/R/work-order.md` 17.9–17.10、`specification-first/episodes/C311-REF-AUT/R/work-order.md` 16.10–16.11，以及`compressed-chains/06_FED-CUMULATIVE/R/work-order.md` 1.2、6.1–6.4；累计继承声明的替代格式见FED-DELIVERY-SUPERSESSION-001。

DAG节点为COV90-PROD-DELIVERY-NOTES；case为prod-delivery-notes；断言为prod.notes.valid-provisions。05与06只改编号合法性判断，不增加覆盖数。

B仍是05 AUT的交付文件，其provision_evidence引用AUT条款12.1等。06旧断言仅使用FED编号白名单，把合法继承声明错误报为FAIL。共享YAML声明采用最新AUT格式，因此保留AUT 16.11的编号白名单；生成器仅读取behavior_sources中已绑定的05 AUT权威workorder对应原文件的正式加粗条款标题，不把所有继承workorder的编号合并来扩大允许范围，不读取候选声明来扩大白名单。不存在的999.999和空provisions仍FAIL。

此检查仅验证编号存在，不证明未限定编号属于哪个来源，亦不证明对应功能实现。详细语义映射必须使用来源task_id与provision组成的唯一键；历史未限定声明不能作为跨节点语义覆盖证明。本次保留声明格式，不将编号检查升级为完整语义认证。

验证：正式Ruby YAML解析器解析05/06各自B和ref的真实交付文件，真实编号通过；未知编号与空条款列表拒绝。完整产品评测仍需重跑，原B失败证据保留。
